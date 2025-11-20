"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { api } from "@/lib/api";

interface Team {
  id: number;
  name: string;
  total_points: number;
  player_count: number;
}

export default function NewGamePage() {
  const router = useRouter();
  const [teams, setTeams] = useState<Team[]>([]);
  const [homeTeamId, setHomeTeamId] = useState<string>("");
  const [awayTeamId, setAwayTeamId] = useState<string>("");
  const [gameMode, setGameMode] = useState<string>("basic");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string>("");

  useEffect(() => {
    fetchTeams();
  }, []);

  const fetchTeams = async () => {
    try {
      const data = await api.getUserTeams();
      setTeams(data);
    } catch (error) {
      console.error("Failed to fetch teams:", error);
    }
  };

  const handleCreateGame = async () => {
    if (!homeTeamId || !awayTeamId) {
      setError("Please select both teams");
      return;
    }

    if (homeTeamId === awayTeamId) {
      setError("Home and away teams must be different");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const game = await api.createGame({
        home_team_id: parseInt(homeTeamId),
        away_team_id: parseInt(awayTeamId),
        game_mode: gameMode,
      });
      router.push(`/games/${game.game_id}`);
    } catch (error: any) {
      console.error("Failed to create game:", error);
      setError(error.message || "Failed to create game");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container mx-auto py-8 max-w-2xl">
      <h1 className="text-4xl font-bold mb-2">Create New Game</h1>
      <p className="text-muted-foreground mb-8">
        Select your teams and game mode to begin
      </p>

      <Card>
        <CardHeader>
          <CardTitle>Game Setup</CardTitle>
          <CardDescription>
            Choose the teams that will compete in this game
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          {/* Away Team Selection */}
          <div className="space-y-2">
            <Label htmlFor="away-team">Away Team (Bats First)</Label>
            <Select value={awayTeamId} onValueChange={setAwayTeamId}>
              <SelectTrigger id="away-team">
                <SelectValue placeholder="Select away team" />
              </SelectTrigger>
              <SelectContent>
                {teams.map((team) => (
                  <SelectItem key={team.id} value={team.id.toString()}>
                    {team.name} ({team.player_count} players, {team.total_points} pts)
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          {/* Home Team Selection */}
          <div className="space-y-2">
            <Label htmlFor="home-team">Home Team (Bats Last)</Label>
            <Select value={homeTeamId} onValueChange={setHomeTeamId}>
              <SelectTrigger id="home-team">
                <SelectValue placeholder="Select home team" />
              </SelectTrigger>
              <SelectContent>
                {teams.map((team) => (
                  <SelectItem key={team.id} value={team.id.toString()}>
                    {team.name} ({team.player_count} players, {team.total_points} pts)
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          {/* Game Mode Selection */}
          <div className="space-y-2">
            <Label htmlFor="game-mode">Game Mode</Label>
            <Select value={gameMode} onValueChange={setGameMode}>
              <SelectTrigger id="game-mode">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="basic">Basic - Simple pitch & swing</SelectItem>
                <SelectItem value="advanced">Advanced - With fielding & baserunning</SelectItem>
                <SelectItem value="expert">Expert - Full rules with strategy cards</SelectItem>
              </SelectContent>
            </Select>
          </div>

          {error && (
            <div className="bg-destructive/15 text-destructive px-4 py-3 rounded-md">
              {error}
            </div>
          )}

          <div className="flex gap-4">
            <Button
              onClick={handleCreateGame}
              disabled={loading || !homeTeamId || !awayTeamId}
              className="flex-1"
            >
              {loading ? "Creating..." : "Create Game"}
            </Button>
            <Button
              variant="outline"
              onClick={() => router.back()}
            >
              Cancel
            </Button>
          </div>
        </CardContent>
      </Card>

      {teams.length === 0 && (
        <Card className="mt-6">
          <CardContent className="py-6 text-center">
            <p className="text-muted-foreground mb-4">
              You need to create teams before starting a game
            </p>
            <Button onClick={() => router.push("/teams")}>
              Create Your First Team
            </Button>
          </CardContent>
        </Card>
      )}
    </div>
  );
}

