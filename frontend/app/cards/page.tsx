'use client';

import { useState, useEffect, useCallback } from 'react';
import { api, type PlayerCardSummary, type CardSet, type Team, type CardFilters } from '@/lib/api';
import { CardGrid } from '@/components/cards/CardGrid';
import { CardFilters as CardFiltersComponent } from '@/components/cards/CardFilters';
import { SearchBar } from '@/components/cards/SearchBar';
import { Pagination } from '@/components/cards/Pagination';
import { Skeleton } from '@/components/ui/skeleton';

export default function CardsPage() {
  const [cards, setCards] = useState<PlayerCardSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  
  // Pagination state
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [total, setTotal] = useState(0);
  
  // Filter state
  const [filters, setFilters] = useState<CardFilters>({
    page: 1,
    page_size: 20,
  });
  
  // Metadata
  const [cardSets, setCardSets] = useState<CardSet[]>([]);
  const [teams, setTeams] = useState<Team[]>([]);

  // Load metadata on mount
  useEffect(() => {
    const loadMetadata = async () => {
      try {
        const [setsData, teamsData] = await Promise.all([
          api.getCardSets(),
          api.getTeams(),
        ]);
        setCardSets(setsData);
        setTeams(teamsData);
      } catch (err) {
        console.error('Failed to load metadata:', err);
      }
    };
    loadMetadata();
  }, []);

  // Load cards when filters change
  useEffect(() => {
    const loadCards = async () => {
      setLoading(true);
      setError(null);
      
      try {
        const response = await api.getCards({ ...filters, page });
        setCards(response.items);
        setTotalPages(response.pages);
        setTotal(response.total);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load cards');
        console.error('Failed to load cards:', err);
      } finally {
        setLoading(false);
      }
    };

    loadCards();
  }, [filters, page]);

  const handleFilterChange = useCallback((newFilters: Partial<CardFilters>) => {
    setFilters(prev => ({ ...prev, ...newFilters }));
    setPage(1); // Reset to first page when filters change
  }, []);

  const handleSearch = useCallback((search: string) => {
    setFilters(prev => ({ ...prev, search: search || undefined }));
    setPage(1);
  }, []);

  const handlePageChange = useCallback((newPage: number) => {
    setPage(newPage);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }, []);

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="mb-8">
        <h1 className="text-4xl font-bold mb-2">MLB Showdown Cards</h1>
        <p className="text-muted-foreground">
          Browse and search player cards from all MLB Showdown sets
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Filters Sidebar */}
        <aside className="lg:col-span-1">
          <div className="sticky top-4">
            <CardFiltersComponent
              filters={filters}
              cardSets={cardSets}
              teams={teams}
              onFilterChange={handleFilterChange}
            />
          </div>
        </aside>

        {/* Main Content */}
        <main className="lg:col-span-3">
          {/* Search Bar */}
          <div className="mb-6">
            <SearchBar
              initialValue={filters.search || ''}
              onSearch={handleSearch}
              placeholder="Search by player name..."
            />
          </div>

          {/* Results Summary */}
          {!loading && (
            <div className="mb-4 text-sm text-muted-foreground">
              {total > 0 ? (
                <>
                  Showing {(page - 1) * (filters.page_size || 20) + 1}-
                  {Math.min(page * (filters.page_size || 20), total)} of {total} cards
                </>
              ) : (
                'No cards found'
              )}
            </div>
          )}

          {/* Error State */}
          {error && (
            <div className="rounded-lg border border-destructive bg-destructive/10 p-4 mb-6">
              <p className="text-sm text-destructive">{error}</p>
            </div>
          )}

          {/* Loading State */}
          {loading && (
            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
              {Array.from({ length: 6 }).map((_, i) => (
                <Skeleton key={i} className="h-[400px] rounded-lg" />
              ))}
            </div>
          )}

          {/* Cards Grid */}
          {!loading && cards.length > 0 && (
            <>
              <CardGrid cards={cards} />
              
              {/* Pagination */}
              {totalPages > 1 && (
                <div className="mt-8">
                  <Pagination
                    currentPage={page}
                    totalPages={totalPages}
                    onPageChange={handlePageChange}
                  />
                </div>
              )}
            </>
          )}

          {/* Empty State */}
          {!loading && cards.length === 0 && !error && (
            <div className="text-center py-12">
              <p className="text-muted-foreground mb-4">
                No cards found matching your criteria
              </p>
              <button
                onClick={() => {
                  setFilters({ page: 1, page_size: 20 });
                  setPage(1);
                }}
                className="text-primary hover:underline"
              >
                Clear all filters
              </button>
            </div>
          )}
        </main>
      </div>
    </div>
  );
}

