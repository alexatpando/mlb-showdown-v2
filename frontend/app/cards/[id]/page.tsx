'use client';

import { useState, useEffect } from 'react';
import { useParams, useRouter } from 'next/navigation';
import Link from 'next/link';
import { api, type PlayerCard } from '@/lib/api';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Skeleton } from '@/components/ui/skeleton';
import { ArrowLeft } from 'lucide-react';

export default function CardDetailPage() {
  const params = useParams();
  const router = useRouter();
  const cardId = params.id as string;
  
  const [card, setCard] = useState<PlayerCard | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [imageError, setImageError] = useState(false);
  const [imageLoading, setImageLoading] = useState(true);

  useEffect(() => {
    const loadCard = async () => {
      try {
        setLoading(true);
        setError(null);
        const data = await api.getCard(parseInt(cardId));
        setCard(data);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load card');
        console.error('Failed to load card:', err);
      } finally {
        setLoading(false);
      }
    };

    if (cardId) {
      loadCard();
    }
  }, [cardId]);

  if (loading) {
    return (
      <div className="container mx-auto px-4 py-8">
        <Skeleton className="h-8 w-32 mb-6" />
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          <Skeleton className="h-[600px]" />
          <div className="space-y-4">
            <Skeleton className="h-12 w-3/4" />
            <Skeleton className="h-6 w-1/2" />
            <Skeleton className="h-[400px]" />
          </div>
        </div>
      </div>
    );
  }

  if (error || !card) {
    return (
      <div className="container mx-auto px-4 py-8">
        <Button variant="ghost" onClick={() => router.push('/cards')} className="mb-6">
          <ArrowLeft className="w-4 h-4 mr-2" />
          Back to Cards
        </Button>
        <Card className="border-destructive">
          <CardContent className="pt-6">
            <p className="text-destructive">{error || 'Card not found'}</p>
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 py-8">
      {/* Back Button */}
      <Button variant="ghost" onClick={() => router.push('/cards')} className="mb-6">
        <ArrowLeft className="w-4 h-4 mr-2" />
        Back to Cards
      </Button>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Card Image Section */}
        <div>
          <Card>
            <CardContent className="p-6">
              <div className="aspect-[5/7] bg-gradient-to-br from-primary/10 to-primary/5 rounded-lg overflow-hidden relative">
                {!imageError ? (
                  <>
                    {imageLoading && (
                      <div className="absolute inset-0 flex items-center justify-center">
                        <div className="text-center">
                          <div className="animate-pulse text-muted-foreground text-xl mb-2">
                            Generating card image...
                          </div>
                          <Skeleton className="h-8 w-32 mx-auto" />
                        </div>
                      </div>
                    )}
                    <img
                      src={`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api'}/cards/${card.id}/image`}
                      alt={`${card.universal_player.name} card`}
                      className="w-full h-full object-contain"
                      onLoad={() => setImageLoading(false)}
                      onError={() => {
                        setImageError(true);
                        setImageLoading(false);
                      }}
                    />
                  </>
                ) : (
                  <div className="flex items-center justify-center h-full">
                    <div className="text-center">
                      <div className="text-9xl font-bold mb-4">{card.command}</div>
                      <div className="text-2xl text-muted-foreground">
                        {card.player_type === 'HITTER' ? 'ON-BASE' : 'CONTROL'}
                      </div>
                      <div className="mt-4 text-lg text-muted-foreground">
                        {card.outs} OUTS
                      </div>
                    </div>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Card Details Section */}
        <div className="space-y-6">
          {/* Header */}
          <div>
            <div className="flex items-start justify-between mb-2">
              <h1 className="text-4xl font-bold">{card.universal_player.name}</h1>
              <Badge variant={card.player_type === 'HITTER' ? 'default' : 'secondary'} className="text-lg px-3 py-1">
                {card.player_type}
              </Badge>
            </div>
            <div className="flex gap-3 text-muted-foreground">
              <span className="text-lg">{card.season}</span>
              <span>•</span>
              <span className="text-lg">{card.card_set.name} Set</span>
            </div>
          </div>

          {/* Core Stats */}
          <Card>
            <CardHeader>
              <CardTitle>Core Statistics</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-3 gap-4 text-center">
                <div>
                  <div className="text-sm text-muted-foreground mb-1">
                    {card.player_type === 'HITTER' ? 'On-Base' : 'Control'}
                  </div>
                  <div className="text-3xl font-bold">{card.command}</div>
                </div>
                <div>
                  <div className="text-sm text-muted-foreground mb-1">Outs</div>
                  <div className="text-3xl font-bold">{card.outs}</div>
                </div>
                <div>
                  <div className="text-sm text-muted-foreground mb-1">Points</div>
                  <div className="text-3xl font-bold">{card.points}</div>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Chart Results */}
          <Card>
            <CardHeader>
              <CardTitle>Chart Results</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
                {Object.entries(card.chart).map(([result, count]) => (
                  count > 0 && (
                    <div key={result} className="border rounded-lg p-3 text-center">
                      <div className="font-mono text-sm text-muted-foreground mb-1">{result}</div>
                      <div className="text-2xl font-bold">{count}</div>
                    </div>
                  )
                ))}
              </div>
            </CardContent>
          </Card>

          {/* Additional Stats */}
          {(card.speed || card.fielding || card.ip) && (
            <Card>
              <CardHeader>
                <CardTitle>Additional Stats</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                {card.speed && (
                  <div className="flex justify-between">
                    <span className="text-muted-foreground">Speed</span>
                    <span className="font-semibold">{card.speed}</span>
                  </div>
                )}
                {card.fielding && Object.keys(card.fielding).length > 0 && (
                  <div>
                    <div className="text-muted-foreground mb-2">Fielding</div>
                    <div className="flex flex-wrap gap-2">
                      {Object.entries(card.fielding).map(([pos, rating]) => (
                        <Badge key={pos} variant="outline">
                          {pos} {rating >= 0 ? '+' : ''}{rating}
                        </Badge>
                      ))}
                    </div>
                  </div>
                )}
                {card.ip && (
                  <div className="flex justify-between">
                    <span className="text-muted-foreground">Innings Pitched</span>
                    <span className="font-semibold">{card.ip}</span>
                  </div>
                )}
                {card.positions && card.positions.length > 0 && (
                  <div>
                    <div className="text-muted-foreground mb-2">Positions</div>
                    <div className="flex flex-wrap gap-2">
                      {card.positions.map((pos) => (
                        <Badge key={pos} variant="secondary">{pos}</Badge>
                      ))}
                    </div>
                  </div>
                )}
                {card.icons && card.icons.length > 0 && (
                  <div>
                    <div className="text-muted-foreground mb-2">Icons</div>
                    <div className="flex flex-wrap gap-2">
                      {card.icons.map((icon) => (
                        <Badge key={icon}>{icon}</Badge>
                      ))}
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>
          )}

          {/* Player Info */}
          <Card>
            <CardHeader>
              <CardTitle>Player Information</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2">
              {card.universal_player.bats && (
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Bats</span>
                  <span>{card.universal_player.bats === 'L' ? 'Left' : card.universal_player.bats === 'R' ? 'Right' : 'Switch'}</span>
                </div>
              )}
              {card.universal_player.throws && (
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Throws</span>
                  <span>{card.universal_player.throws === 'L' ? 'Left' : 'Right'}</span>
                </div>
              )}
              {card.universal_player.height && (
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Height</span>
                  <span>{card.universal_player.height}</span>
                </div>
              )}
              {card.universal_player.weight && (
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Weight</span>
                  <span>{card.universal_player.weight} lbs</span>
                </div>
              )}
            </CardContent>
          </Card>

          {/* Projected Stats */}
          {card.projected_stats && (
            <Card>
              <CardHeader>
                <CardTitle>Projected Stats</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-3 gap-4 text-center">
                  {card.projected_stats.obp && (
                    <div>
                      <div className="text-sm text-muted-foreground mb-1">OBP</div>
                      <div className="text-lg font-semibold">{card.projected_stats.obp.toFixed(3)}</div>
                    </div>
                  )}
                  {card.projected_stats.slg && (
                    <div>
                      <div className="text-sm text-muted-foreground mb-1">SLG</div>
                      <div className="text-lg font-semibold">{card.projected_stats.slg.toFixed(3)}</div>
                    </div>
                  )}
                  {card.projected_stats.ops && (
                    <div>
                      <div className="text-sm text-muted-foreground mb-1">OPS</div>
                      <div className="text-lg font-semibold">{card.projected_stats.ops.toFixed(3)}</div>
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
}

