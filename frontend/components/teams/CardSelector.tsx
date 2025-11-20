'use client';

import { useState, useEffect } from 'react';
import { api, PlayerCardSummary, CardFilters } from '@/lib/api';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Badge } from '@/components/ui/badge';
import { X, Search, Plus } from 'lucide-react';
import { SearchBar } from '@/components/cards/SearchBar';
import { Pagination } from '@/components/cards/Pagination';

interface CardSelectorProps {
  onSelect: (cardId: number) => void;
  onClose: () => void;
  currentPoints: number;
  maxPoints: number;
}

export default function CardSelector({
  onSelect,
  onClose,
  currentPoints,
  maxPoints,
}: CardSelectorProps) {
  const [cards, setCards] = useState<PlayerCardSummary[]>([]);
  const [loading, setLoading] = useState(false);
  const [filters, setFilters] = useState<CardFilters>({
    page: 1,
    page_size: 20,
  });
  const [totalPages, setTotalPages] = useState(1);

  const pointsRemaining = maxPoints - currentPoints;

  useEffect(() => {
    loadCards();
  }, [filters]);

  const loadCards = async () => {
    try {
      setLoading(true);
      const result = await api.getCards(filters);
      setCards(result.items);
      setTotalPages(result.pages);
    } catch (err) {
      console.error('Failed to load cards:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = (query: string) => {
    setFilters({ ...filters, search: query, page: 1 });
  };

  const canAddCard = (points: number) => {
    return currentPoints + points <= maxPoints;
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 z-50 flex items-center justify-center p-4">
      <div className="bg-white rounded-lg shadow-xl w-full max-w-6xl max-h-[90vh] overflow-hidden flex flex-col">
        {/* Header */}
        <div className="border-b p-4 flex items-center justify-between">
          <div>
            <h2 className="text-2xl font-bold">Add Player to Roster</h2>
            <p className="text-sm text-gray-600 mt-1">
              Points Remaining: <span className="font-bold text-blue-600">{pointsRemaining}</span>
            </p>
          </div>
          <Button variant="ghost" size="sm" onClick={onClose}>
            <X className="w-5 h-5" />
          </Button>
        </div>

        {/* Filters */}
        <div className="border-b p-4 bg-gray-50">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <Label htmlFor="search">Search</Label>
              <SearchBar onSearch={handleSearch} />
            </div>

            <div>
              <Label htmlFor="playerType">Player Type</Label>
              <Select
                value={filters.player_type || ''}
                onValueChange={(value) =>
                  setFilters({
                    ...filters,
                    player_type: value as 'HITTER' | 'PITCHER' | undefined,
                    page: 1,
                  })
                }
              >
                <SelectTrigger>
                  <SelectValue placeholder="All Types" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">All Types</SelectItem>
                  <SelectItem value="HITTER">Hitter</SelectItem>
                  <SelectItem value="PITCHER">Pitcher</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <div>
              <Label htmlFor="maxPoints">Max Points</Label>
              <Input
                id="maxPoints"
                type="number"
                placeholder="Max points"
                value={filters.max_points || ''}
                onChange={(e) =>
                  setFilters({
                    ...filters,
                    max_points: e.target.value ? parseInt(e.target.value) : undefined,
                    page: 1,
                  })
                }
              />
            </div>
          </div>
        </div>

        {/* Card List */}
        <div className="flex-1 overflow-y-auto p-4">
          {loading ? (
            <div className="text-center py-12">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-gray-900 mx-auto"></div>
              <p className="mt-4 text-gray-600">Loading cards...</p>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {cards.map((card) => {
                const canAdd = canAddCard(card.points);
                return (
                  <Card
                    key={card.id}
                    className={`${!canAdd ? 'opacity-50' : 'hover:shadow-lg'} transition-shadow`}
                  >
                    <CardContent className="p-4">
                      <div className="flex items-start justify-between mb-2">
                        <div className="flex-1">
                          <h3 className="font-semibold text-gray-900">
                            {card.player_name}
                          </h3>
                          <p className="text-sm text-gray-600">
                            {card.set_name} • {card.season}
                          </p>
                        </div>
                        <Badge variant={card.player_type === 'HITTER' ? 'default' : 'secondary'}>
                          {card.player_type}
                        </Badge>
                      </div>

                      <div className="grid grid-cols-2 gap-2 text-sm mb-3">
                        <div>
                          <span className="text-gray-600">Command:</span>{' '}
                          <span className="font-medium">{card.command}</span>
                        </div>
                        <div>
                          <span className="text-gray-600">Outs:</span>{' '}
                          <span className="font-medium">{card.outs}</span>
                        </div>
                        {card.speed && (
                          <div>
                            <span className="text-gray-600">Speed:</span>{' '}
                            <span className="font-medium">{card.speed}</span>
                          </div>
                        )}
                        <div>
                          <span className="text-gray-600">Points:</span>{' '}
                          <span className="font-bold text-blue-600">{card.points}</span>
                        </div>
                      </div>

                      {card.positions && card.positions.length > 0 && (
                        <div className="mb-3 flex gap-1 flex-wrap">
                          {card.positions.map((pos) => (
                            <Badge key={pos} variant="outline" className="text-xs">
                              {pos}
                            </Badge>
                          ))}
                        </div>
                      )}

                      <Button
                        size="sm"
                        className="w-full"
                        disabled={!canAdd}
                        onClick={() => onSelect(card.id)}
                      >
                        <Plus className="w-4 h-4 mr-2" />
                        {canAdd ? 'Add to Roster' : 'Exceeds Budget'}
                      </Button>
                    </CardContent>
                  </Card>
                );
              })}
            </div>
          )}
        </div>

        {/* Pagination */}
        <div className="border-t p-4">
          <Pagination
            currentPage={filters.page || 1}
            totalPages={totalPages}
            onPageChange={(page) => setFilters({ ...filters, page })}
          />
        </div>
      </div>
    </div>
  );
}

