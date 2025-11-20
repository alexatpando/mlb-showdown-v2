'use client';

import { useState } from 'react';
import Link from 'next/link';
import Image from 'next/image';
import { Card, CardContent, CardFooter, CardHeader } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import type { PlayerCardSummary } from '@/lib/api';

interface CardGridProps {
  cards: PlayerCardSummary[];
}

export function CardGrid({ cards }: CardGridProps) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
      {cards.map((card) => (
        <CardItem key={card.id} card={card} />
      ))}
    </div>
  );
}

interface CardItemProps {
  card: PlayerCardSummary;
}

function CardItem({ card }: CardItemProps) {
  const [imageError, setImageError] = useState(false);
  const [imageLoading, setImageLoading] = useState(true);
  const imageUrl = `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api'}/cards/${card.id}/image`;

  return (
    <Link href={`/cards/${card.id}`} className="block">
      <Card className="hover:shadow-lg transition-shadow cursor-pointer h-full">
        <CardHeader>
          <div className="flex justify-between items-start mb-2">
            <h3 className="font-bold text-lg line-clamp-1">{card.player_name}</h3>
            <Badge variant={card.player_type === 'HITTER' ? 'default' : 'secondary'}>
              {card.player_type}
            </Badge>
          </div>
          <div className="flex gap-2 text-sm text-muted-foreground">
            <span>{card.season}</span>
            <span>•</span>
            <span>{card.set_name}</span>
          </div>
        </CardHeader>

        <CardContent>
          {/* Card image */}
          <div className="aspect-[5/7] bg-gradient-to-br from-primary/10 to-primary/5 rounded-lg overflow-hidden mb-4 relative">
            {!imageError ? (
              <>
                {imageLoading && (
                  <div className="absolute inset-0 flex items-center justify-center">
                    <div className="animate-pulse text-muted-foreground">Loading...</div>
                  </div>
                )}
                <img
                  src={imageUrl}
                  alt={`${card.player_name} card`}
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
                <div className="text-center text-muted-foreground">
                  <div className="text-6xl font-bold">{card.command}</div>
                  <div className="text-sm">
                    {card.player_type === 'HITTER' ? 'ON-BASE' : 'CONTROL'}
                  </div>
                </div>
              </div>
            )}
          </div>

          {/* Key Stats */}
          <div className="grid grid-cols-3 gap-2 text-center">
            <div>
              <div className="text-xs text-muted-foreground">
                {card.player_type === 'HITTER' ? 'On-Base' : 'Control'}
              </div>
              <div className="font-bold">{card.command}</div>
            </div>
            <div>
              <div className="text-xs text-muted-foreground">Outs</div>
              <div className="font-bold">{card.outs}</div>
            </div>
            <div>
              <div className="text-xs text-muted-foreground">Points</div>
              <div className="font-bold">{card.points}</div>
            </div>
          </div>

          {/* Speed for hitters */}
          {card.player_type === 'HITTER' && card.speed && (
            <div className="mt-3 text-center">
              <span className="text-xs text-muted-foreground">Speed: </span>
              <span className="font-semibold">{card.speed}</span>
            </div>
          )}

          {/* Positions */}
          {card.positions && card.positions.length > 0 && (
            <div className="mt-3 flex flex-wrap gap-1 justify-center">
              {card.positions.map((pos) => (
                <Badge key={pos} variant="outline" className="text-xs">
                  {pos}
                </Badge>
              ))}
            </div>
          )}

          {/* Icons */}
          {card.icons && card.icons.length > 0 && (
            <div className="mt-3 flex flex-wrap gap-1 justify-center">
              {card.icons.map((icon) => (
                <Badge key={icon} variant="secondary" className="text-xs">
                  {icon}
                </Badge>
              ))}
            </div>
          )}
        </CardContent>

        <CardFooter className="text-xs text-muted-foreground justify-center">
          Click to view details
        </CardFooter>
      </Card>
    </Link>
  );
}

