'use client';

import { useEffect, useState } from 'react';
import { useParams } from 'next/navigation';
import { useAuth, withAuth } from '@/lib/auth';
import { api, ShowdownTeamWithRoster, TeamPlayerWithCard } from '@/lib/api';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { Skeleton } from '@/components/ui/skeleton';
import RosterDisplay from '@/components/teams/RosterDisplay';
import CardSelector from '@/components/teams/CardSelector';
import ValidationPanel from '@/components/teams/ValidationPanel';
import LineupBuilder from '@/components/teams/LineupBuilder';
import TeamExport from '@/components/teams/TeamExport';
import { Plus, Users, DollarSign, Download } from 'lucide-react';

function TeamBuilderPage() {
  const params = useParams();
  const teamId = parseInt(params.id as string);
  const { user } = useAuth();
  
  const [team, setTeam] = useState<ShowdownTeamWithRoster | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showCardSelector, setShowCardSelector] = useState(false);
  const [showLineupBuilder, setShowLineupBuilder] = useState(false);
  const [showExport, setShowExport] = useState(false);

  useEffect(() => {
    loadTeam();
  }, [teamId]);

  const loadTeam = async () => {
    try {
      setLoading(true);
      setError(null);
      const teamData = await api.getTeamWithRoster(teamId);
      setTeam(teamData);
    } catch (err: any) {
      setError(err.message || 'Failed to load team');
    } finally {
      setLoading(false);
    }
  };

  const handleAddPlayer = async (cardId: number) => {
    try {
      await api.addPlayerToTeam(teamId, { player_card_id: cardId });
      await loadTeam();
      setShowCardSelector(false);
    } catch (err: any) {
      alert(err.message || 'Failed to add player');
    }
  };

  const handleRemovePlayer = async (cardId: number) => {
    if (!confirm('Remove this player from the roster?')) return;

    try {
      await api.removePlayerFromTeam(teamId, cardId);
      await loadTeam();
    } catch (err: any) {
      alert(err.message || 'Failed to remove player');
    }
  };

  if (loading) {
    return (
      <div className="container mx-auto px-4 py-8">
        <Skeleton className="h-12 w-64 mb-4" />
        <Skeleton className="h-96" />
      </div>
    );
  }

  if (error || !team) {
    return (
      <div className="container mx-auto px-4 py-8">
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
          {error || 'Team not found'}
        </div>
      </div>
    );
  }

  const canAddPlayers = team.player_count < 25 && team.total_points < 5000;
  const hitters = team.team_players.filter(
    (tp) => tp.player_card.player_type === 'HITTER'
  );
  const pitchers = team.team_players.filter(
    (tp) => tp.player_card.player_type === 'PITCHER'
  );

  return (
    <div className="container mx-auto px-4 py-8">
      {/* Header */}
      <div className="mb-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">{team.name}</h1>
            {team.description && (
              <p className="text-gray-600 mt-1">{team.description}</p>
            )}
          </div>
          <div className="flex gap-2">
            <Button
              variant="outline"
              size="sm"
              onClick={() => setShowExport(!showExport)}
            >
              <Download className="w-4 h-4 mr-2" />
              Export
            </Button>
            <Button
              variant="outline"
              onClick={() => setShowLineupBuilder(!showLineupBuilder)}
            >
              {showLineupBuilder ? 'Hide Lineup' : 'Manage Lineup'}
            </Button>
            <Button
              onClick={() => setShowCardSelector(true)}
              disabled={!canAddPlayers}
            >
              <Plus className="w-4 h-4 mr-2" />
              Add Player
            </Button>
          </div>
        </div>
      </div>

      {/* Team Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
        <Card className="p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600 mb-1">Players</p>
              <p className="text-3xl font-bold">
                {team.player_count} <span className="text-lg text-gray-400">/ 25</span>
              </p>
            </div>
            <Users className="w-12 h-12 text-blue-600" />
          </div>
          <div className="mt-4 bg-gray-200 rounded-full h-2">
            <div
              className="bg-blue-600 h-2 rounded-full transition-all"
              style={{ width: `${(team.player_count / 25) * 100}%` }}
            />
          </div>
        </Card>

        <Card className="p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600 mb-1">Points</p>
              <p className="text-3xl font-bold">
                {team.total_points}{' '}
                <span className="text-lg text-gray-400">/ 5000</span>
              </p>
            </div>
            <DollarSign className="w-12 h-12 text-green-600" />
          </div>
          <div className="mt-4 bg-gray-200 rounded-full h-2">
            <div
              className={`h-2 rounded-full transition-all ${
                team.total_points > 5000 ? 'bg-red-600' : 'bg-green-600'
              }`}
              style={{
                width: `${Math.min((team.total_points / 5000) * 100, 100)}%`,
              }}
            />
          </div>
        </Card>

        <ValidationPanel teamId={teamId} />
      </div>

      {/* Export Panel */}
      {showExport && (
        <div className="mb-6">
          <TeamExport teamId={teamId} />
        </div>
      )}

      {/* Lineup Builder (if shown) */}
      {showLineupBuilder && (
        <div className="mb-6">
          <LineupBuilder
            team={team}
            onUpdate={loadTeam}
            onClose={() => setShowLineupBuilder(false)}
          />
        </div>
      )}

      {/* Roster Display */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div>
          <h2 className="text-2xl font-bold text-gray-900 mb-4">
            Hitters ({hitters.length})
          </h2>
          <RosterDisplay
            players={hitters}
            onRemove={handleRemovePlayer}
            emptyMessage="No hitters on roster"
          />
        </div>

        <div>
          <h2 className="text-2xl font-bold text-gray-900 mb-4">
            Pitchers ({pitchers.length})
          </h2>
          <RosterDisplay
            players={pitchers}
            onRemove={handleRemovePlayer}
            emptyMessage="No pitchers on roster"
          />
        </div>
      </div>

      {/* Card Selector Modal */}
      {showCardSelector && (
        <CardSelector
          onSelect={handleAddPlayer}
          onClose={() => setShowCardSelector(false)}
          currentPoints={team.total_points}
          maxPoints={5000}
        />
      )}
    </div>
  );
}

export default withAuth(TeamBuilderPage);

