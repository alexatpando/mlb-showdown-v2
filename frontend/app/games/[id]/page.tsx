"use client";

import { useParams } from "next/navigation";
import { useGameSocket } from "@/lib/hooks/useGameSocket";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { api } from "@/lib/api";
import { useState } from "react";
import { Scoreboard } from "@/components/game/Scoreboard";
import { GameLog } from "@/components/game/GameLog";
import { LineupDisplay } from "@/components/game/LineupDisplay";
import { PitcherStatus } from "@/components/game/PitcherStatus";
import { BaseballDiamond } from "@/components/game/BaseballDiamond";
import { DiceRoller } from "@/components/game/DiceRoller";
import InGameLineupManager from "@/components/game/InGameLineupManager";
import { useAuth } from "@/lib/auth";

export default function GameBoardPage() {
  const params = useParams();
  const gameId = params.id as string;
  const [startingGame, setStartingGame] = useState(false);
  const [startError, setStartError] = useState<string>("");
  const { user } = useAuth();
  
  const { connected, gameState, events, error, pitch, swing, continueTurn } = useGameSocket(gameId);

  const handleStartGame = async () => {
    setStartingGame(true);
    setStartError("");
    try {
      await api.startGame(gameId);
      // Game state will update via WebSocket
    } catch (error: any) {
      console.error("Failed to start game:", error);
      setStartError(error.message || "Failed to start game");
    } finally {
      setStartingGame(false);
    }
  };

  if (!connected) {
    return (
      <div className="container mx-auto py-8">
        <Card>
          <CardContent className="py-12 text-center">
            <p className="text-muted-foreground mb-2">Connecting to game...</p>
            {error && (
              <Alert variant="destructive" className="mt-4 max-w-md mx-auto">
                <AlertDescription>{error}</AlertDescription>
              </Alert>
            )}
          </CardContent>
        </Card>
      </div>
    );
  }

  if (!gameState) {
    return (
      <div className="container mx-auto py-8">
        <Card>
          <CardContent className="py-12 text-center">
            <p className="text-muted-foreground">Loading game state...</p>
          </CardContent>
        </Card>
      </div>
    );
  }

  // Check if game needs to be started
  if (gameState.current_state === "setup") {
    return (
      <div className="container mx-auto py-8">
        <div className="mb-4">
          <div className="flex justify-between items-center">
            <h1 className="text-3xl font-bold">Game Setup</h1>
            <Badge variant={connected ? "default" : "destructive"}>
              {connected ? "Connected" : "Disconnected"}
            </Badge>
          </div>
          <p className="text-muted-foreground mt-2">
            Configure your lineups before starting the game.
          </p>
        </div>

        {user && gameState.home_team_id && gameState.away_team_id && (
          <InGameLineupManager
            homeTeamId={gameState.home_team_id}
            awayTeamId={gameState.away_team_id}
            currentUserId={user.id}
          />
        )}

        <Card>
          <CardContent className="py-8 text-center">
            {startError && (
              <Alert variant="destructive" className="mb-4 max-w-md mx-auto">
                <AlertDescription>{startError}</AlertDescription>
              </Alert>
            )}
            
            <Button 
              onClick={handleStartGame} 
              disabled={startingGame}
              size="lg"
            >
              {startingGame ? "Starting Game..." : "Start Game"}
            </Button>
            
            <p className="text-xs text-muted-foreground mt-4">
              Both teams need at least 9 players with batting orders and 1 starting pitcher.
            </p>
          </CardContent>
        </Card>
      </div>
    );
  }

  const getStateDisplay = () => {
    switch (gameState.current_state) {
      case "at_bat":
        return "At Bat - Ready to Pitch";
      case "pitch":
        return "Pitch Rolled - Ready to Swing";
      case "result":
        return "Result Processed - Continue";
      case "inning_start":
        return "Starting Inning";
      case "inning_end":
        return "Inning Complete";
      case "game_end":
        return "Game Over";
      default:
        return gameState.current_state;
    }
  };

  const getAvailableAction = () => {
    switch (gameState.current_state) {
      case "at_bat":
        return { label: "Roll Pitch", action: pitch };
      case "pitch":
        return { label: "Roll Swing", action: swing };
      case "result":
      case "inning_end":
      case "inning_start":
        return { label: "Continue", action: continueTurn };
      default:
        return null;
    }
  };

  const action = getAvailableAction();
  const lastEvent = events[events.length - 1];

  return (
    <div className="container mx-auto py-4">
      {/* Header */}
      <div className="mb-4">
        <div className="flex justify-between items-center">
          <h1 className="text-3xl font-bold">MLB Showdown Game</h1>
          <Badge variant={connected ? "default" : "destructive"}>
            {connected ? "Connected" : "Disconnected"}
          </Badge>
        </div>
      </div>

      {error && (
        <Alert variant="destructive" className="mb-4">
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Main Game Area */}
        <div className="lg:col-span-2 space-y-4">
          {/* Scoreboard */}
          <Scoreboard
            homeScore={gameState.home_score}
            awayScore={gameState.away_score}
            currentInning={gameState.current_inning}
            inningHalf={gameState.inning_half}
            homeTeamName={`Team ${gameState.home_team_id}`}
            awayTeamName={`Team ${gameState.away_team_id}`}
          />
          
          {/* Outs Display */}
          <Card>
            <CardContent className="pt-6">
              <div className="text-center">
                <p className="text-sm text-muted-foreground mb-2">Outs</p>
                <div className="flex justify-center gap-2">
                  {[0, 1, 2].map((outNum) => (
                    <div
                      key={outNum}
                      className={`w-8 h-8 rounded-full border-2 ${
                        outNum < gameState.outs
                          ? "bg-destructive border-destructive"
                          : "border-muted"
                      }`}
                    />
                  ))}
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Baseball Diamond */}
          <BaseballDiamond
            bases={gameState.bases}
            animated={true}
          />

          {/* Game State & Actions */}
          <Card>
            <CardContent className="pt-6">
              <div className="space-y-4">
                <div>
                  <p className="text-sm text-muted-foreground">Game State</p>
                  <p className="text-lg font-semibold">{getStateDisplay()}</p>
                </div>

                {action && (
                  <Button
                    onClick={action.action}
                    size="lg"
                    className="w-full"
                  >
                    {action.label}
                  </Button>
                )}

                {lastEvent && (
                  <div className="p-4 bg-muted rounded-lg">
                    <p className="text-sm font-semibold mb-1">Last Event:</p>
                    <p className="text-sm">
                      {lastEvent.event_type} - {JSON.stringify(lastEvent.data).slice(0, 100)}
                    </p>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Sidebar */}
        <div className="space-y-4">
          {/* Pitcher Status */}
          <PitcherStatus
            pitcherId={gameState.current_pitcher_id}
            pitcherName={gameState.current_pitcher_id ? `Card #${gameState.current_pitcher_id}` : undefined}
          />

          {/* Current Batter */}
          <Card>
            <CardContent className="pt-6">
              <div>
                <p className="text-xs text-muted-foreground">Current Batter</p>
                <p className="font-semibold text-lg">
                  Card #{gameState.current_batter_id || "N/A"}
                </p>
                <p className="text-sm text-muted-foreground mt-1">
                  #{gameState.current_batter_index + 1} in order
                </p>
              </div>
            </CardContent>
          </Card>

          {/* Batting Lineup */}
          {gameState.inning_half === "top" && gameState.away_lineup.length > 0 && (
            <LineupDisplay
              lineup={gameState.away_lineup}
              currentBatterIndex={gameState.current_batter_index}
              title="Away Lineup"
            />
          )}
          {gameState.inning_half === "bottom" && gameState.home_lineup.length > 0 && (
            <LineupDisplay
              lineup={gameState.home_lineup}
              currentBatterIndex={gameState.current_batter_index}
              title="Home Lineup"
            />
          )}

          {/* Event Log */}
          <GameLog events={events} maxHeight="400px" />
        </div>
      </div>
    </div>
  );
}

