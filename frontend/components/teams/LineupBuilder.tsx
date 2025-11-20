'use client';

import { useState } from 'react';
import { DndContext, closestCenter, KeyboardSensor, PointerSensor, useSensor, useSensors, DragEndEvent } from '@dnd-kit/core';
import { arrayMove, SortableContext, sortableKeyboardCoordinates, verticalListSortingStrategy, useSortable } from '@dnd-kit/sortable';
import { CSS } from '@dnd-kit/utilities';
import { api, ShowdownTeamWithRoster, TeamPlayerWithCard } from '@/lib/api';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Badge } from '@/components/ui/badge';
import { GripVertical, Save, X } from 'lucide-react';

interface LineupBuilderProps {
  team: ShowdownTeamWithRoster;
  onUpdate: () => void;
  onClose: () => void;
}

const POSITIONS = ['C', '1B', '2B', '3B', 'SS', 'LF', 'CF', 'RF', 'DH'];

interface SortablePlayerProps {
  player: TeamPlayerWithCard;
  battingOrder: number;
  onPositionChange: (cardId: number, position: string) => void;
}

function SortablePlayer({ player, battingOrder, onPositionChange }: SortablePlayerProps) {
  const {
    attributes,
    listeners,
    setNodeRef,
    transform,
    transition,
    isDragging,
  } = useSortable({ id: player.id.toString() });

  const style = {
    transform: CSS.Transform.toString(transform),
    transition,
    opacity: isDragging ? 0.5 : 1,
  };

  return (
    <div
      ref={setNodeRef}
      style={style}
      className="flex items-center gap-3 p-3 bg-white border rounded-lg"
    >
      <div {...attributes} {...listeners} className="cursor-grab active:cursor-grabbing">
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

export default function LineupBuilder({ team, onUpdate, onClose }: LineupBuilderProps) {
  const hitters = team.team_players.filter((tp) => tp.player_card.player_type === 'HITTER');
  const pitchers = team.team_players.filter((tp) => tp.player_card.player_type === 'PITCHER');

  const [battingOrder, setBattingOrder] = useState<TeamPlayerWithCard[]>(
    hitters
      .filter((h) => h.batting_order)
      .sort((a, b) => (a.batting_order || 0) - (b.batting_order || 0))
  );
  
  const [starters, setStarters] = useState<number[]>(
    pitchers.filter((p) => p.is_starter).map((p) => p.player_card_id)
  );

  const [saving, setSaving] = useState(false);

  const sensors = useSensors(
    useSensor(PointerSensor),
    useSensor(KeyboardSensor, {
      coordinateGetter: sortableKeyboardCoordinates,
    })
  );

  const handleDragEnd = (event: DragEndEvent) => {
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
    setBattingOrder([...battingOrder, player]);
  };

  const handleRemoveFromBattingOrder = (playerId: number) => {
    setBattingOrder(battingOrder.filter((p) => p.id !== playerId));
  };

  const handlePositionChange = async (cardId: number, position: string) => {
    try {
      await api.updatePlayerLineup(team.id, cardId, { position });
    } catch (err) {
      console.error('Failed to update position:', err);
    }
  };

  const handleToggleStarter = (cardId: number) => {
    if (starters.includes(cardId)) {
      setStarters(starters.filter((id) => id !== cardId));
    } else {
      setStarters([...starters, cardId]);
    }
  };

  const handleSave = async () => {
    try {
      setSaving(true);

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

      await onUpdate();
      onClose();
    } catch (err) {
      alert('Failed to save lineup');
    } finally {
      setSaving(false);
    }
  };

  const availableHitters = hitters.filter(
    (h) => !battingOrder.find((b) => b.id === h.id)
  );

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <CardTitle>Lineup Manager</CardTitle>
          <div className="flex gap-2">
            <Button onClick={handleSave} disabled={saving}>
              <Save className="w-4 h-4 mr-2" />
              {saving ? 'Saving...' : 'Save Lineup'}
            </Button>
            <Button variant="outline" onClick={onClose}>
              <X className="w-4 h-4 mr-2" />
              Cancel
            </Button>
          </div>
        </div>
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Batting Order */}
          <div>
            <h3 className="text-lg font-semibold mb-4">Batting Order</h3>
            {battingOrder.length === 0 ? (
              <p className="text-gray-600 text-sm mb-4">
                No players in batting order. Add hitters from the right.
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
                      />
                    ))}
                  </SortableContext>
                </DndContext>
              </div>
            )}

            {availableHitters.length > 0 && (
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
                  }`}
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
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}

