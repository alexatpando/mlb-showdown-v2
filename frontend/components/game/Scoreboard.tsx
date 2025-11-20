/**
 * Traditional baseball scoreboard with inning-by-inning scoring
 */

import { Card, CardContent } from "@/components/ui/card";

interface ScoreboardProps {
  homeScore: number;
  awayScore: number;
  currentInning: number;
  inningHalf: string;
  homeTeamName?: string;
  awayTeamName?: string;
}

export function Scoreboard({
  homeScore,
  awayScore,
  currentInning,
  inningHalf,
  homeTeamName = "Home",
  awayTeamName = "Away",
}: ScoreboardProps) {
  const innings = Array.from({ length: Math.max(9, currentInning) }, (_, i) => i + 1);

  return (
    <Card>
      <CardContent className="p-4">
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b">
                <th className="text-left py-2 px-2 min-w-[80px]">Team</th>
                {innings.map((inning) => (
                  <th
                    key={inning}
                    className={`text-center py-2 px-2 min-w-[32px] ${
                      inning === currentInning ? "bg-primary/10 font-bold" : ""
                    }`}
                  >
                    {inning}
                  </th>
                ))}
                <th className="text-center py-2 px-2 min-w-[40px] font-bold border-l-2">R</th>
              </tr>
            </thead>
            <tbody>
              {/* Away Team */}
              <tr className="border-b">
                <td className="py-2 px-2 font-semibold">{awayTeamName}</td>
                {innings.map((inning) => (
                  <td
                    key={inning}
                    className={`text-center py-2 px-2 ${
                      inning === currentInning && inningHalf === "top"
                        ? "bg-primary/10"
                        : ""
                    }`}
                  >
                    {inning < currentInning || (inning === currentInning && inningHalf === "bottom")
                      ? "-"
                      : ""}
                  </td>
                ))}
                <td className="text-center py-2 px-2 font-bold text-lg border-l-2">
                  {awayScore}
                </td>
              </tr>
              
              {/* Home Team */}
              <tr>
                <td className="py-2 px-2 font-semibold">{homeTeamName}</td>
                {innings.map((inning) => (
                  <td
                    key={inning}
                    className={`text-center py-2 px-2 ${
                      inning === currentInning && inningHalf === "bottom"
                        ? "bg-primary/10"
                        : ""
                    }`}
                  >
                    {inning < currentInning ? "-" : ""}
                  </td>
                ))}
                <td className="text-center py-2 px-2 font-bold text-lg border-l-2">
                  {homeScore}
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        
        {/* Current Inning Indicator */}
        <div className="mt-3 pt-3 border-t text-center">
          <p className="text-sm text-muted-foreground">
            <span className="font-semibold">
              {inningHalf === "top" ? "Top" : "Bottom"} of {currentInning}
              {currentInning === 1 ? "st" : currentInning === 2 ? "nd" : currentInning === 3 ? "rd" : "th"}
            </span>
          </p>
        </div>
      </CardContent>
    </Card>
  );
}

