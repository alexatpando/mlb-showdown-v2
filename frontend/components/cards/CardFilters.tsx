import { Label } from '@/components/ui/label';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import type { CardFilters, CardSet, Team } from '@/lib/api';

interface CardFiltersProps {
  filters: CardFilters;
  cardSets: CardSet[];
  teams: Team[];
  onFilterChange: (filters: Partial<CardFilters>) => void;
}

export function CardFilters({ filters, cardSets, teams, onFilterChange }: CardFiltersProps) {
  const handleClearFilters = () => {
    onFilterChange({
      set_id: undefined,
      season: undefined,
      player_type: undefined,
      team_abbreviation: undefined,
      min_points: undefined,
      max_points: undefined,
      min_command: undefined,
      max_command: undefined,
    });
  };

  const hasActiveFilters = Boolean(
    filters.set_id ||
    filters.season ||
    filters.player_type ||
    filters.team_abbreviation ||
    filters.min_points ||
    filters.max_points ||
    filters.min_command ||
    filters.max_command
  );

  return (
    <Card>
      <CardHeader>
        <div className="flex justify-between items-center">
          <CardTitle>Filters</CardTitle>
          {hasActiveFilters && (
            <Button
              variant="ghost"
              size="sm"
              onClick={handleClearFilters}
              className="h-8 text-xs"
            >
              Clear
            </Button>
          )}
        </div>
      </CardHeader>
      <CardContent className="space-y-4">
        {/* Card Set */}
        <div className="space-y-2">
          <Label htmlFor="set">Card Set</Label>
          <Select
            value={filters.set_id?.toString() || 'all'}
            onValueChange={(value) =>
              onFilterChange({ set_id: value === 'all' ? undefined : parseInt(value) })
            }
          >
            <SelectTrigger id="set">
              <SelectValue placeholder="All Sets" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Sets</SelectItem>
              {cardSets.map((set) => (
                <SelectItem key={set.id} value={set.id.toString()}>
                  {set.name}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>

        {/* Season */}
        <div className="space-y-2">
          <Label htmlFor="season">Season</Label>
          <Input
            id="season"
            type="number"
            placeholder="e.g. 2001"
            value={filters.season || ''}
            onChange={(e) =>
              onFilterChange({ season: e.target.value ? parseInt(e.target.value) : undefined })
            }
            min="1900"
            max={new Date().getFullYear()}
          />
        </div>

        {/* Player Type */}
        <div className="space-y-2">
          <Label htmlFor="type">Player Type</Label>
          <Select
            value={filters.player_type || 'all'}
            onValueChange={(value) =>
              onFilterChange({ player_type: value === 'all' ? undefined : (value as 'HITTER' | 'PITCHER') })
            }
          >
            <SelectTrigger id="type">
              <SelectValue placeholder="All Types" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Types</SelectItem>
              <SelectItem value="HITTER">Hitters</SelectItem>
              <SelectItem value="PITCHER">Pitchers</SelectItem>
            </SelectContent>
          </Select>
        </div>

        {/* Team */}
        <div className="space-y-2">
          <Label htmlFor="team">Team</Label>
          <Select
            value={filters.team_abbreviation || 'all'}
            onValueChange={(value) =>
              onFilterChange({ team_abbreviation: value === 'all' ? undefined : value })
            }
          >
            <SelectTrigger id="team">
              <SelectValue placeholder="All Teams" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Teams</SelectItem>
              {teams.map((team) => (
                <SelectItem key={team.id} value={team.abbreviation}>
                  {team.name}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>

        {/* Points Range */}
        <div className="space-y-2">
          <Label>Points Range</Label>
          <div className="grid grid-cols-2 gap-2">
            <Input
              type="number"
              placeholder="Min"
              value={filters.min_points || ''}
              onChange={(e) =>
                onFilterChange({ min_points: e.target.value ? parseInt(e.target.value) : undefined })
              }
              min="0"
            />
            <Input
              type="number"
              placeholder="Max"
              value={filters.max_points || ''}
              onChange={(e) =>
                onFilterChange({ max_points: e.target.value ? parseInt(e.target.value) : undefined })
              }
              min="0"
            />
          </div>
        </div>

        {/* Command Range */}
        <div className="space-y-2">
          <Label>Command/On-Base Range</Label>
          <div className="grid grid-cols-2 gap-2">
            <Input
              type="number"
              placeholder="Min"
              value={filters.min_command || ''}
              onChange={(e) =>
                onFilterChange({ min_command: e.target.value ? parseInt(e.target.value) : undefined })
              }
              min="1"
              max="20"
            />
            <Input
              type="number"
              placeholder="Max"
              value={filters.max_command || ''}
              onChange={(e) =>
                onFilterChange({ max_command: e.target.value ? parseInt(e.target.value) : undefined })
              }
              min="1"
              max="20"
            />
          </div>
        </div>
      </CardContent>
    </Card>
  );
}

