/**
 * Display batting lineup with current batter highlighted
 */

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

interface Player {
  id: number;
  name: string;
  position?: string;
}

interface LineupDisplayProps {
  lineup: number[];
  currentBatterIndex: number;
  title?: string;
  playerCards?: Record<number, Player>;
}

export function LineupDisplay({
  lineup,
  currentBatterIndex,
  title = "Batting Order",
  playerCards = {},
}: LineupDisplayProps) {
  return (
    <Card>
      <CardHeader className="pb-3">
        <CardTitle className="text-lg">{title}</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-2">
          {lineup.map((playerId, index) => {
            const player = playerCards[playerId];
            const isCurrent = index === currentBatterIndex;
            const isOnDeck = index === (currentBatterIndex + 1) % lineup.length;

            return (
              <div
                key={index}
                className={`p-2 rounded-lg flex items-center justify-between ${
                  isCurrent
                    ? "bg-primary text-primary-foreground font-semibold"
                    : isOnDeck
                    ? "bg-primary/20"
                    : "bg-muted"
                }`}
              >
                <div className="flex items-center gap-2">
                  <span className="text-sm font-bold w-6">{index + 1}.</span>
                  <div>
                    <p className="text-sm">
                      {player?.name || `Card #${playerId}`}
                    </p>
                    {player?.position && (
                      <p className="text-xs opacity-75">{player.position}</p>
                    )}
                  </div>
                </div>
                {isCurrent && (
                  <Badge variant="secondary" className="text-xs">
                    At Bat
                  </Badge>
                )}
                {isOnDeck && !isCurrent && (
                  <Badge variant="outline" className="text-xs">
                    On Deck
                  </Badge>
                )}
              </div>
            );
          })}
        </div>
      </CardContent>
    </Card>
  );
}

