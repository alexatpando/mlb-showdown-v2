'use client';

import { useState, useEffect } from 'react';
import { DndContext, closestCenter, KeyboardSensor, PointerSensor, useSensor, useSensors, DragEndEvent } from '@dnd-kit/core';
import { arrayMove, SortableContext, sortableKeyboardCoordinates, verticalListSortingStrategy, useSortable } from '@dnd-kit/sortable';
import { CSS } from '@dnd-kit/utilities';
import { api, ShowdownTeamWithRoster, TeamPlayerWithCard } from '@/lib/api';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { GripVertical, Save, Lock, AlertCircle } from 'lucide-react';
import { Skeleton } from '@/components/ui/skeleton';

interface InGameLineupManagerProps {
  homeTeamId: number;
  awayTeamId: number;
  currentUserId: number;
}

const POSITIONS = ['C', '1B', '2B', '3B', 'SS', 'LF', 'CF', 'RF', 'DH'];

interface SortablePlayerProps {
  player: TeamPlayerWithCard;
  battingOrder: number;
  onPositionChange: (cardId: number, position: string) => void;
  disabled: boolean;
}

function SortablePlayer({ player, battingOrder, onPositionChange, disabled }: SortablePlayerProps) {
  const {
    attributes,
    listeners,
    setNodeRef,
    transform,
    transition,
    isDragging,
  } = useSortable({ id: player.id.toString(), disabled });

  const style = {
    transform: CSS.Transform.toString(transform),
    transition,
    opacity: isDragging ? 0.5 : 1,
  };

  return (
    <div
      ref={setNodeRef}
      style={style}
      className={`flex items-center gap-3 p-3 bg-white border rounded-lg ${disabled ? 'opacity-60' : ''}`}
    >
      <div {...attributes} {...listeners} className={disabled ? 'cursor-not-allowed' : 'cursor-grab active:cursor-grabbing'}>
        <GripVertical className="w-5 h-5 text-gray-400" />
      </div>
      
      <div className="flex items-center justify-center w-8 h-8 bg-blue-600 text-white rounded-full font-bold">
        {battingOrder}
      </div>

      <div className="flex-1">
        <p className="font-semibold text-gray-900">{player.player_card.player_name}</p>
        <p className="text-sm text-gray-600">
          {player.player_card.set_name} • {player.player_card.points} pts
        </p>
      </div>

      <div className="w-32">
        <Select
          value={player.position || ''}
          onValueChange={(value) => onPositionChange(player.player_card_id, value)}
          disabled={disabled}
        >
          <SelectTrigger size="sm">
            <SelectValue placeholder="Position" />
          </SelectTrigger>
          <SelectContent>
            {player.player_card.positions?.map((pos) => (
              <SelectItem key={pos} value={pos}>
                {pos}
              </SelectItem>
            )) || POSITIONS.map((pos) => (
              <SelectItem key={pos} value={pos}>
                {pos}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      <div className="flex gap-1">
        <Badge variant="outline" className="text-xs">
          CMD: {player.player_card.command}
        </Badge>
        {player.player_card.speed && (
          <Badge variant="outline" className="text-xs">
            SPD: {player.player_card.speed}
          </Badge>
        )}
      </div>
    </div>
  );
}

interface TeamLineupEditorProps {
  team: ShowdownTeamWithRoster | null;
  loading: boolean;
  canEdit: boolean;
  onSave: () => Promise<void>;
  saving: boolean;
}

function TeamLineupEditor({ team, loading, canEdit, onSave, saving }: TeamLineupEditorProps) {
  const [battingOrder, setBattingOrder] = useState<TeamPlayerWithCard[]>([]);
  const [starters, setStarters] = useState<number[]>([]);
  const [localSaving, setLocalSaving] = useState(false);

  const sensors = useSensors(
    useSensor(PointerSensor),
    useSensor(KeyboardSensor, {
      coordinateGetter: sortableKeyboardCoordinates,
    })
  );

  useEffect(() => {
    if (team) {
      const hitters = team.team_players.filter((tp) => tp.player_card.player_type === 'HITTER');
      const pitchers = team.team_players.filter((tp) => tp.player_card.player_type === 'PITCHER');
      
      setBattingOrder(
        hitters
          .filter((h) => h.batting_order)
          .sort((a, b) => (a.batting_order || 0) - (b.batting_order || 0))
      );
      
      setStarters(pitchers.filter((p) => p.is_starter).map((p) => p.player_card_id));
    }
  }, [team]);

  if (loading) {
    return (
      <div className="space-y-4">
        <Skeleton className="h-12 w-full" />
        <Skeleton className="h-12 w-full" />
        <Skeleton className="h-12 w-full" />
      </div>
    );
  }

  if (!team) {
    return (
      <Alert>
        <AlertCircle className="h-4 w-4" />
        <AlertDescription>Failed to load team data</AlertDescription>
      </Alert>
    );
  }

  const hitters = team.team_players.filter((tp) => tp.player_card.player_type === 'HITTER');
  const pitchers = team.team_players.filter((tp) => tp.player_card.player_type === 'PITCHER');
  const availableHitters = hitters.filter((h) => !battingOrder.find((b) => b.id === h.id));

  const handleDragEnd = (event: DragEndEvent) => {
    if (!canEdit) return;
    
    const { active, over } = event;

    if (over && active.id !== over.id) {
      setBattingOrder((items) => {
        const oldIndex = items.findIndex((item) => item.id.toString() === active.id);
        const newIndex = items.findIndex((item) => item.id.toString() === over.id);
        return arrayMove(items, oldIndex, newIndex);
      });
    }
  };

  const handleAddToBattingOrder = (player: TeamPlayerWithCard) => {
    if (!canEdit) return;
    setBattingOrder([...battingOrder, player]);
  };

  const handleRemoveFromBattingOrder = (playerId: number) => {
    if (!canEdit) return;
    setBattingOrder(battingOrder.filter((p) => p.id !== playerId));
  };

  const handlePositionChange = async (cardId: number, position: string) => {
    if (!canEdit || !team) return;
    
    try {
      await api.updatePlayerLineup(team.id, cardId, { position });
    } catch (err) {
      console.error('Failed to update position:', err);
    }
  };

  const handleToggleStarter = (cardId: number) => {
    if (!canEdit) return;
    
    if (starters.includes(cardId)) {
      setStarters(starters.filter((id) => id !== cardId));
    } else {
      setStarters([...starters, cardId]);
    }
  };

  const handleSave = async () => {
    if (!canEdit || !team) return;
    
    try {
      setLocalSaving(true);

      // Update batting order
      for (let i = 0; i < battingOrder.length; i++) {
        await api.updatePlayerLineup(team.id, battingOrder[i].player_card_id, {
          batting_order: i + 1,
        });
      }

      // Clear batting order for hitters not in lineup
      const inLineup = battingOrder.map((p) => p.player_card_id);
      for (const hitter of hitters) {
        if (!inLineup.includes(hitter.player_card_id) && hitter.batting_order) {
          await api.updatePlayerLineup(team.id, hitter.player_card_id, {
            batting_order: undefined,
          });
        }
      }

      // Update starting pitchers and set their position to "P"
      for (const pitcher of pitchers) {
        const isStarter = starters.includes(pitcher.player_card_id);
        if (pitcher.is_starter !== isStarter || (isStarter && pitcher.position !== 'P')) {
          await api.updatePlayerLineup(team.id, pitcher.player_card_id, {
            is_starter: isStarter,
            position: isStarter ? 'P' : undefined, // Set position to "P" for starters
          });
        }
      }

      await onSave();
    } catch (err) {
      alert('Failed to save lineup');
    } finally {
      setLocalSaving(false);
    }
  };

  const isValid = battingOrder.length >= 9 && starters.length >= 1;

  return (
    <div className="space-y-4">
      {!canEdit && (
        <Alert>
          <Lock className="h-4 w-4" />
          <AlertDescription>
            You don&apos;t own this team. Lineup is read-only.
          </AlertDescription>
        </Alert>
      )}

      {!isValid && (
        <Alert variant="destructive">
          <AlertCircle className="h-4 w-4" />
          <AlertDescription>
            Team needs at least 9 batters in lineup and 1 starting pitcher to start the game.
          </AlertDescription>
        </Alert>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Batting Order */}
        <div>
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold">Batting Order ({battingOrder.length}/9+)</h3>
            {canEdit && (
              <Button onClick={handleSave} disabled={localSaving || saving} size="sm">
                <Save className="w-4 h-4 mr-2" />
                {localSaving || saving ? 'Saving...' : 'Save'}
              </Button>
            )}
          </div>
          
          {battingOrder.length === 0 ? (
            <p className="text-gray-600 text-sm mb-4">
              No players in batting order. {canEdit ? 'Add hitters from below.' : ''}
            </p>
          ) : (
            <div className="space-y-2 mb-4">
              <DndContext
                sensors={sensors}
                collisionDetection={closestCenter}
                onDragEnd={handleDragEnd}
              >
                <SortableContext
                  items={battingOrder.map((p) => p.id.toString())}
                  strategy={verticalListSortingStrategy}
                >
                  {battingOrder.map((player, index) => (
                    <SortablePlayer
                      key={player.id}
                      player={player}
                      battingOrder={index + 1}
                      onPositionChange={handlePositionChange}
                      disabled={!canEdit}
                    />
                  ))}
                </SortableContext>
              </DndContext>
            </div>
          )}

          {canEdit && availableHitters.length > 0 && (
            <div>
              <h4 className="text-sm font-semibold text-gray-700 mb-2">
                Available Hitters
              </h4>
              <div className="space-y-2">
                {availableHitters.map((player) => (
                  <div
                    key={player.id}
                    className="flex items-center justify-between p-2 bg-gray-50 rounded"
                  >
                    <span className="text-sm font-medium">
                      {player.player_card.player_name}
                    </span>
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => handleAddToBattingOrder(player)}
                    >
                      Add
                    </Button>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Starting Pitchers */}
        <div>
          <h3 className="text-lg font-semibold mb-4">
            Starting Pitchers ({starters.length}/4)
          </h3>
          <div className="space-y-2">
            {pitchers.map((pitcher) => (
              <div
                key={pitcher.id}
                className={`p-3 border rounded-lg ${
                  starters.includes(pitcher.player_card_id)
                    ? 'border-blue-600 bg-blue-50'
                    : 'bg-white'
                } ${!canEdit ? 'opacity-60' : ''}`}
              >
                <div className="flex items-center justify-between">
                  <div className="flex-1">
                    <p className="font-semibold text-gray-900">
                      {pitcher.player_card.player_name}
                    </p>
                    <p className="text-sm text-gray-600">
                      {pitcher.player_card.set_name} • {pitcher.player_card.points} pts
                    </p>
                  </div>
                  {canEdit && (
                    <Button
                      size="sm"
                      variant={
                        starters.includes(pitcher.player_card_id)
                          ? 'default'
                          : 'outline'
                      }
                      onClick={() => handleToggleStarter(pitcher.player_card_id)}
                    >
                      {starters.includes(pitcher.player_card_id)
                        ? 'Starter'
                        : 'Add'}
                    </Button>
                  )}
                  {!canEdit && starters.includes(pitcher.player_card_id) && (
                    <Badge>Starter</Badge>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

export default function InGameLineupManager({ 
  homeTeamId, 
  awayTeamId, 
  currentUserId 
}: InGameLineupManagerProps) {
  const [homeTeam, setHomeTeam] = useState<ShowdownTeamWithRoster | null>(null);
  const [awayTeam, setAwayTeam] = useState<ShowdownTeamWithRoster | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    loadTeams();
  }, [homeTeamId, awayTeamId]);

  const loadTeams = async () => {
    try {
      setLoading(true);
      const [home, away] = await Promise.all([
        api.getTeamWithRoster(homeTeamId),
        api.getTeamWithRoster(awayTeamId),
      ]);
      setHomeTeam(home);
      setAwayTeam(away);
    } catch (err) {
      console.error('Failed to load teams:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async () => {
    setSaving(true);
    try {
      await loadTeams();
    } finally {
      setSaving(false);
    }
  };

  const canEditHome = homeTeam?.user_id === currentUserId;
  const canEditAway = awayTeam?.user_id === currentUserId;

  return (
    <Card className="mb-6">
      <CardHeader>
        <CardTitle>Setup Lineups</CardTitle>
        <p className="text-sm text-muted-foreground">
          Configure batting orders and starting pitchers before starting the game.
        </p>
      </CardHeader>
      <CardContent>
        <Tabs defaultValue="home" className="w-full">
          <TabsList className="grid w-full grid-cols-2">
            <TabsTrigger value="home">
              Home Team: {homeTeam?.name || `Team ${homeTeamId}`}
              {canEditHome && <Badge variant="outline" className="ml-2">You</Badge>}
            </TabsTrigger>
            <TabsTrigger value="away">
              Away Team: {awayTeam?.name || `Team ${awayTeamId}`}
              {canEditAway && <Badge variant="outline" className="ml-2">You</Badge>}
            </TabsTrigger>
          </TabsList>
          
          <TabsContent value="home" className="mt-6">
            <TeamLineupEditor
              team={homeTeam}
              loading={loading}
              canEdit={canEditHome}
              onSave={handleSave}
              saving={saving}
            />
          </TabsContent>
          
          <TabsContent value="away" className="mt-6">
            <TeamLineupEditor
              team={awayTeam}
              loading={loading}
              canEdit={canEditAway}
              onSave={handleSave}
              saving={saving}
            />
          </TabsContent>
        </Tabs>
      </CardContent>
    </Card>
  );
}

