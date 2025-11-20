/**
 * Event history log for the game
 */

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { ScrollArea } from "@/components/ui/scroll-area";

interface GameEvent {
  event_type: string;
  game_id: string;
  timestamp: string;
  data: any;
  event_id: string;
}

interface GameLogProps {
  events: GameEvent[];
  maxHeight?: string;
}

export function GameLog({ events, maxHeight = "400px" }: GameLogProps) {
  const getEventColor = (eventType: string) => {
    const colors: Record<string, string> = {
      pitch: "bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200",
      swing: "bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200",
      result: "bg-purple-100 text-purple-800 dark:bg-purple-900 dark:text-purple-200",
      score: "bg-amber-100 text-amber-800 dark:bg-amber-900 dark:text-amber-200",
      inning_change: "bg-slate-100 text-slate-800 dark:bg-slate-900 dark:text-slate-200",
      state_change: "bg-cyan-100 text-cyan-800 dark:bg-cyan-900 dark:text-cyan-200",
      error: "bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200",
    };
    return colors[eventType] || "bg-gray-100 text-gray-800";
  };

  const getEventDescription = (event: GameEvent) => {
    const { event_type, data } = event;

    switch (event_type) {
      case "pitch":
        return `Pitch: Rolled ${data.roll} + ${data.pitcher_command} = ${data.pitcher_total} ${
          data.pitcher_advantage ? "(Pitcher advantage)" : "(Batter advantage)"
        }`;
      
      case "swing":
        return `Swing: Rolled ${data.roll} → ${data.result}`;
      
      case "result":
        return `Result: ${data.description} - ${data.runs_scored} run(s) scored`;
      
      case "inning_change":
        return `${data.inning_half === "top" ? "Top" : "Bottom"} of inning ${data.inning}`;
      
      case "state_change":
        return `Game state: ${data.previous_state} → ${data.new_state}`;
      
      case "game_state_update":
        return `State update: ${data.current_state}`;
      
      case "score":
        return `${data.team} scored ${data.runs} run(s)!`;
      
      case "error":
        return `Error: ${data.error_message}`;
      
      default:
        return `${event_type}`;
    }
  };

  const formatTime = (timestamp: string) => {
    const date = new Date(timestamp);
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
  };

  return (
    <Card>
      <CardHeader className="pb-3">
        <CardTitle className="text-lg">Game Log</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-2" style={{ maxHeight, overflowY: "auto" }}>
          {events.length === 0 ? (
            <p className="text-sm text-muted-foreground text-center py-8">
              No events yet. Start the game to see the action!
            </p>
          ) : (
            <>
              {[...events].reverse().map((event, idx) => (
                <div
                  key={event.event_id || idx}
                  className="p-3 bg-muted rounded-lg hover:bg-muted/80 transition-colors"
                >
                  <div className="flex items-start justify-between gap-2 mb-1">
                    <Badge
                      variant="outline"
                      className={`text-xs ${getEventColor(event.event_type)}`}
                    >
                      {event.event_type}
                    </Badge>
                    <span className="text-xs text-muted-foreground">
                      {formatTime(event.timestamp)}
                    </span>
                  </div>
                  <p className="text-sm">
                    {getEventDescription(event)}
                  </p>
                </div>
              ))}
            </>
          )}
        </div>
      </CardContent>
    </Card>
  );
}

