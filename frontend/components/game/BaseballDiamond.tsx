/**
 * Interactive baseball diamond showing runners on base
 */

import { Card, CardContent } from "@/components/ui/card";

interface BaseballDiamondProps {
  bases: (number | null)[];
  playerNames?: Record<number, string>;
  animated?: boolean;
}

export function BaseballDiamond({ bases, playerNames = {}, animated = true }: BaseballDiamondProps) {
  const hasRunner = (baseNum: number) => bases[baseNum] !== null;
  const getRunnerName = (baseNum: number) => {
    const playerId = bases[baseNum];
    if (playerId && playerNames[playerId]) {
      return playerNames[playerId];
    }
    return playerId ? `#${playerId}` : "";
  };

  return (
    <Card>
      <CardContent className="pt-6">
        <div className="relative w-full aspect-square max-w-lg mx-auto p-4">
          {/* SVG Diamond */}
          <svg viewBox="0 0 200 200" className="w-full h-full">
            {/* Infield */}
            <polygon
              points="100,30 170,100 100,170 30,100"
              className="fill-green-200 dark:fill-green-900/30 stroke-green-600 dark:stroke-green-400"
              strokeWidth="2"
            />
            
            {/* Outfield */}
            <path
              d="M 30,100 Q 50,50 100,30 Q 150,50 170,100 L 100,100 Z"
              className="fill-green-100 dark:fill-green-900/20"
            />
            
            {/* Base Paths */}
            <line x1="100" y1="170" x2="170" y2="100" className="stroke-muted" strokeWidth="1" />
            <line x1="170" y1="100" x2="100" y2="30" className="stroke-muted" strokeWidth="1" />
            <line x1="100" y1="30" x2="30" y2="100" className="stroke-muted" strokeWidth="1" />
            <line x1="30" y1="100" x2="100" y2="170" className="stroke-muted" strokeWidth="1" />
            
            {/* Home Plate */}
            <polygon
              points="100,175 95,170 95,165 105,165 105,170"
              className={`${
                hasRunner(0)
                  ? "fill-primary stroke-primary"
                  : "fill-white dark:fill-slate-700 stroke-foreground"
              }`}
              strokeWidth="2"
            />
            
            {/* First Base */}
            <rect
              x="165"
              y="95"
              width="10"
              height="10"
              className={`${
                hasRunner(1)
                  ? "fill-primary stroke-primary"
                  : "fill-white dark:fill-slate-700 stroke-foreground"
              } ${animated && hasRunner(1) ? "animate-pulse" : ""}`}
              strokeWidth="2"
            />
            
            {/* Second Base */}
            <rect
              x="95"
              y="25"
              width="10"
              height="10"
              transform="rotate(45 100 30)"
              className={`${
                hasRunner(2)
                  ? "fill-primary stroke-primary"
                  : "fill-white dark:fill-slate-700 stroke-foreground"
              } ${animated && hasRunner(2) ? "animate-pulse" : ""}`}
              strokeWidth="2"
            />
            
            {/* Third Base */}
            <rect
              x="25"
              y="95"
              width="10"
              height="10"
              className={`${
                hasRunner(3)
                  ? "fill-primary stroke-primary"
                  : "fill-white dark:fill-slate-700 stroke-foreground"
              } ${animated && hasRunner(3) ? "animate-pulse" : ""}`}
              strokeWidth="2"
            />
            
            {/* Base Labels */}
            <text x="100" y="192" textAnchor="middle" className="text-xs fill-current">Home</text>
            <text x="182" y="105" textAnchor="middle" className="text-xs fill-current">1st</text>
            <text x="100" y="20" textAnchor="middle" className="text-xs fill-current">2nd</text>
            <text x="18" y="105" textAnchor="middle" className="text-xs fill-current">3rd</text>
          </svg>

          {/* Runner Names */}
          {[1, 2, 3].map((baseNum) => {
            if (!hasRunner(baseNum)) return null;
            
            const positions = {
              1: { bottom: "20%", right: "15%" },
              2: { top: "15%", left: "50%", transform: "translateX(-50%)" },
              3: { bottom: "20%", left: "15%" },
            };

            return (
              <div
                key={baseNum}
                className="absolute bg-primary text-primary-foreground px-2 py-1 rounded text-xs font-semibold shadow-lg"
                style={positions[baseNum as keyof typeof positions]}
              >
                {getRunnerName(baseNum)}
              </div>
            );
          })}
        </div>

        {/* Base Status Summary */}
        <div className="mt-4 text-center text-sm text-muted-foreground">
          {bases.filter((b) => b !== null).length > 0 ? (
            <span className="font-semibold">
              {bases.filter((b) => b !== null).length} runner(s) on base
            </span>
          ) : (
            <span>Bases empty</span>
          )}
        </div>
      </CardContent>
    </Card>
  );
}

