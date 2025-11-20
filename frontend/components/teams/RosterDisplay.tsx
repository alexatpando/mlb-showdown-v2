'use client';

import { TeamPlayerWithCard } from '@/lib/api';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Trash2 } from 'lucide-react';

interface RosterDisplayProps {
  players: TeamPlayerWithCard[];
  onRemove: (cardId: number) => void;
  emptyMessage?: string;
}

export default function RosterDisplay({
  players,
  onRemove,
  emptyMessage = 'No players',
}: RosterDisplayProps) {
  if (players.length === 0) {
    return (
      <Card className="p-8 text-center text-gray-500">
        {emptyMessage}
      </Card>
    );
  }

  return (
    <div className="space-y-3">
      {players.map((tp) => (
        <Card key={tp.id} className="hover:shadow-md transition-shadow">
          <CardContent className="p-4">
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <div className="flex items-center gap-2 mb-2">
                  <h3 className="font-semibold text-gray-900">
                    {tp.player_card.player_name}
                  </h3>
                  {tp.is_starter && (
                    <Badge variant="default" className="text-xs">
                      Starter
                    </Badge>
                  )}
                  {tp.batting_order && (
                    <Badge variant="outline" className="text-xs">
                      #{tp.batting_order}
                    </Badge>
                  )}
                </div>

                <div className="grid grid-cols-2 gap-2 text-sm">
                  <div>
                    <span className="text-gray-600">Set:</span>{' '}
                    <span className="font-medium">{tp.player_card.set_name}</span>
                  </div>
                  <div>
                    <span className="text-gray-600">Season:</span>{' '}
                    <span className="font-medium">{tp.player_card.season}</span>
                  </div>
                  <div>
                    <span className="text-gray-600">Command:</span>{' '}
                    <span className="font-medium">{tp.player_card.command}</span>
                  </div>
                  <div>
                    <span className="text-gray-600">Points:</span>{' '}
                    <span className="font-bold text-blue-600">
                      {tp.player_card.points}
                    </span>
                  </div>
                  {tp.player_card.speed && (
                    <div>
                      <span className="text-gray-600">Speed:</span>{' '}
                      <span className="font-medium">{tp.player_card.speed}</span>
                    </div>
                  )}
                  {tp.position && (
                    <div>
                      <span className="text-gray-600">Position:</span>{' '}
                      <span className="font-medium">{tp.position}</span>
                    </div>
                  )}
                </div>

                {tp.player_card.positions && tp.player_card.positions.length > 0 && (
                  <div className="mt-2 flex gap-1">
                    {tp.player_card.positions.map((pos) => (
                      <Badge key={pos} variant="secondary" className="text-xs">
                        {pos}
                      </Badge>
                    ))}
                  </div>
                )}
              </div>

              <Button
                variant="ghost"
                size="sm"
                className="text-red-600 hover:text-red-700 hover:bg-red-50"
                onClick={() => onRemove(tp.player_card_id)}
              >
                <Trash2 className="w-4 h-4" />
              </Button>
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}

