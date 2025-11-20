/**
 * Dice roller component with visual d20 display
 */

import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { useState, useEffect } from "react";

interface DiceRollerProps {
  lastRoll?: number;
  rollType?: string;
  total?: number;
  bonus?: number;
  animated?: boolean;
}

export function DiceRoller({
  lastRoll,
  rollType = "d20",
  total,
  bonus,
  animated = true,
}: DiceRollerProps) {
  const [rolling, setRolling] = useState(false);
  const [displayValue, setDisplayValue] = useState(lastRoll);

  useEffect(() => {
    if (lastRoll && animated) {
      setRolling(true);
      
      // Simulate rolling animation
      let count = 0;
      const interval = setInterval(() => {
        setDisplayValue(Math.floor(Math.random() * 20) + 1);
        count++;
        
        if (count >= 10) {
          clearInterval(interval);
          setDisplayValue(lastRoll);
          setRolling(false);
        }
      }, 50);
      
      return () => clearInterval(interval);
    } else {
      setDisplayValue(lastRoll);
    }
  }, [lastRoll, animated]);

  return (
    <Card className="border-2">
      <CardContent className="pt-6">
        <div className="flex flex-col items-center gap-4">
          {/* Dice Visual */}
          <div
            className={`relative w-32 h-32 flex items-center justify-center rounded-lg border-4 border-primary shadow-lg transition-transform ${
              rolling ? "animate-pulse scale-110" : ""
            }`}
            style={{
              background: "linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
            }}
          >
            <span className="text-6xl font-bold text-white drop-shadow-lg">
              {displayValue || "?"}
            </span>
          </div>

          {/* Roll Information */}
          {lastRoll && (
            <div className="text-center space-y-2">
              <div className="flex items-center gap-2 justify-center">
                <Badge variant="outline" className="text-sm">
                  {rollType}
                </Badge>
                <span className="text-2xl font-bold">{lastRoll}</span>
              </div>
              
              {bonus !== undefined && total !== undefined && (
                <div className="text-sm text-muted-foreground">
                  <span>{lastRoll}</span>
                  <span className="mx-1">+</span>
                  <span>{bonus}</span>
                  <span className="mx-1">=</span>
                  <span className="font-bold text-foreground text-lg">{total}</span>
                </div>
              )}
            </div>
          )}
          
          {!lastRoll && (
            <p className="text-sm text-muted-foreground">
              Ready to roll
            </p>
          )}
        </div>
      </CardContent>
    </Card>
  );
}

