/**
 * Display current pitcher information and status
 */

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

interface PitcherStatusProps {
  pitcherId: number | null;
  pitcherName?: string;
  control?: number;
  inningsPitched?: number;
  maxInningsPitched?: number;
  runsGivenUp?: number;
}

export function PitcherStatus({
  pitcherId,
  pitcherName,
  control,
  inningsPitched = 0,
  maxInningsPitched = 6,
  runsGivenUp = 0,
}: PitcherStatusProps) {
  const isTired = inningsPitched > maxInningsPitched;
  const fatigueLevel = Math.max(0, inningsPitched - maxInningsPitched);

  return (
    <Card>
      <CardHeader className="pb-3">
        <CardTitle className="text-lg">Current Pitcher</CardTitle>
      </CardHeader>
      <CardContent>
        {pitcherId ? (
          <div className="space-y-3">
            <div>
              <p className="font-semibold text-lg">
                {pitcherName || `Card #${pitcherId}`}
              </p>
              {control !== undefined && (
                <p className="text-sm text-muted-foreground">
                  Control: {control}
                </p>
              )}
            </div>

            {/* Innings Pitched */}
            <div>
              <div className="flex justify-between items-center mb-1">
                <span className="text-sm text-muted-foreground">Innings Pitched</span>
                <span className="text-sm font-semibold">
                  {inningsPitched} / {maxInningsPitched}
                </span>
              </div>
              <div className="h-2 bg-muted rounded-full overflow-hidden">
                <div
                  className={`h-full transition-all ${
                    isTired ? "bg-destructive" : "bg-primary"
                  }`}
                  style={{
                    width: `${Math.min(100, (inningsPitched / maxInningsPitched) * 100)}%`,
                  }}
                />
              </div>
              {isTired && (
                <Badge variant="destructive" className="mt-2 text-xs">
                  Tired (-{fatigueLevel} to all pitches)
                </Badge>
              )}
            </div>

            {/* Runs Given Up */}
            <div className="flex justify-between items-center">
              <span className="text-sm text-muted-foreground">Runs Allowed</span>
              <span className="text-sm font-semibold">{runsGivenUp}</span>
            </div>
          </div>
        ) : (
          <p className="text-sm text-muted-foreground text-center py-4">
            No pitcher selected
          </p>
        )}
      </CardContent>
    </Card>
  );
}

