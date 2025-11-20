"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { api } from "@/lib/api";

interface Game {
  id: number;
  game_id: string;
  home_team_id: number;
  away_team_id: number;
  game_mode: string;
  status: string;
  home_score: number;
  away_score: number;
  created_at: string;
}

export default function GamesPage() {
  const [games, setGames] = useState<Game[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState<string>("all");

  useEffect(() => {
    fetchGames();
  }, [filter]);

  const fetchGames = async () => {
    try {
      setLoading(true);
      const status = filter !== "all" ? filter : undefined;
      const data = await api.getGames(status);
      setGames(data);
    } catch (error) {
      console.error("Failed to fetch games:", error);
    } finally {
      setLoading(false);
    }
  };

  const getStatusBadge = (status: string) => {
    const variants: Record<string, "default" | "secondary" | "destructive" | "outline"> = {
      setup: "secondary",
      in_progress: "default",
      completed: "outline",
      abandoned: "destructive",
    };
    return <Badge variant={variants[status] || "default"}>{status}</Badge>;
  };

  return (
    <div className="container mx-auto py-8">
      <div className="flex justify-between items-center mb-8">
        <div>
          <h1 className="text-4xl font-bold">Games</h1>
          <p className="text-muted-foreground mt-2">
            Create and manage your MLB Showdown games
          </p>
        </div>
        <Link href="/games/new">
          <Button size="lg">Create New Game</Button>
        </Link>
      </div>

      {/* Filter Buttons */}
      <div className="flex gap-2 mb-6">
        {["all", "setup", "in_progress", "completed"].map((filterOption) => (
          <Button
            key={filterOption}
            variant={filter === filterOption ? "default" : "outline"}
            onClick={() => setFilter(filterOption)}
          >
            {filterOption.replace("_", " ").toUpperCase()}
          </Button>
        ))}
      </div>

      {/* Games List */}
      {loading ? (
        <div className="text-center py-12">
          <p>Loading games...</p>
        </div>
      ) : games.length === 0 ? (
        <Card>
          <CardContent className="py-12 text-center">
            <p className="text-muted-foreground mb-4">No games found</p>
            <Link href="/games/new">
              <Button>Create Your First Game</Button>
            </Link>
          </CardContent>
        </Card>
      ) : (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {games.map((game) => (
            <Link key={game.id} href={`/games/${game.game_id}`}>
              <Card className="hover:shadow-lg transition-shadow cursor-pointer">
                <CardHeader>
                  <div className="flex justify-between items-start">
                    <CardTitle className="text-lg">
                      Game {game.game_id.slice(0, 8)}
                    </CardTitle>
                    {getStatusBadge(game.status)}
                  </div>
                  <CardDescription>
                    {new Date(game.created_at).toLocaleDateString()}
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-2">
                    <div className="flex justify-between items-center">
                      <span className="text-sm text-muted-foreground">Home Team</span>
                      <span className="font-semibold">Team {game.home_team_id}</span>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-sm text-muted-foreground">Away Team</span>
                      <span className="font-semibold">Team {game.away_team_id}</span>
                    </div>
                    {game.status === "in_progress" || game.status === "completed" ? (
                      <div className="flex justify-between items-center pt-2 border-t">
                        <span className="text-sm text-muted-foreground">Score</span>
                        <span className="font-bold text-lg">
                          {game.away_score} - {game.home_score}
                        </span>
                      </div>
                    ) : null}
                    <div className="flex justify-between items-center">
                      <span className="text-sm text-muted-foreground">Mode</span>
                      <Badge variant="outline">{game.game_mode}</Badge>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}

