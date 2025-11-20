/**
 * React hook for WebSocket game connection
 */

import { useEffect, useState, useCallback, useRef } from "react";
import { GameSocketClient } from "../gameSocket";

export interface GameState {
  game_id: string;
  current_state: string;
  current_inning: number;
  inning_half: string;
  outs: number;
  home_score: number;
  away_score: number;
  bases: (number | null)[];
  current_pitcher_id: number | null;
  current_batter_id: number | null;
  home_lineup: number[];
  away_lineup: number[];
  home_fielding: Record<string, number>;
  away_fielding: Record<string, number>;
}

export interface GameEvent {
  event_type: string;
  game_id: string;
  timestamp: string;
  data: any;
  affected_players: number[];
  event_id: string;
}

export function useGameSocket(gameId: string, userId: number = 1) {
  const [connected, setConnected] = useState(false);
  const [gameState, setGameState] = useState<GameState | null>(null);
  const [events, setEvents] = useState<GameEvent[]>([]);
  const [error, setError] = useState<string | null>(null);
  const socketRef = useRef<GameSocketClient | null>(null);
  const isConnectingRef = useRef(false);

  useEffect(() => {
    // Prevent double connection in React StrictMode
    if (isConnectingRef.current) {
      return;
    }
    isConnectingRef.current = true;

    // Create socket client
    const socket = new GameSocketClient(gameId);
    socketRef.current = socket;

    // Set up event handlers
    socket.onConnect(() => {
      setConnected(true);
      setError(null);
    });

    socket.onDisconnect(() => {
      setConnected(false);
    });

    socket.onError((err) => {
      setError(err.message);
    });

    socket.on("game_state", (state: GameState) => {
      console.log("Received initial game state:", state.current_state);
      setGameState(state);
    });

    socket.on("game_state_update", (event: GameEvent) => {
      console.log("Received game state update:", event.data.current_state);
      setGameState(event.data);
    });

    socket.on("game_event", (event: GameEvent) => {
      setEvents((prev) => [...prev, event]);
      
      // Also check if this event contains state updates
      if (event.data && event.data.game_state) {
        setGameState(event.data.game_state);
      }
    });

    socket.on("error", (errorMsg: any) => {
      setError(errorMsg.message || "An error occurred");
    });

    socket.on("action_result", (result: any) => {
      console.log("Received action result:", result);
      // If the action result contains a new game state, update it
      if (result.game_state) {
        setGameState(result.game_state);
      }
    });

    // Connect with a small delay to avoid race conditions
    const connectTimer = setTimeout(() => {
      socket.connect(userId).catch((err) => {
        setError(err.message);
        isConnectingRef.current = false;
      });
    }, 100);

    // Cleanup
    return () => {
      clearTimeout(connectTimer);
      isConnectingRef.current = false;
      
      // Only disconnect if socket is actually connected or connecting
      if (socket.isConnected() || socket) {
        socket.disconnect();
      }
    };
  }, [gameId, userId]);

  const sendAction = useCallback(
    (actionType: string, parameters: any = {}) => {
      if (socketRef.current) {
        try {
          socketRef.current.sendAction(actionType, parameters);
        } catch (err: any) {
          setError(err.message);
        }
      }
    },
    []
  );

  const pitch = useCallback(() => {
    sendAction("PITCH");
  }, [sendAction]);

  const swing = useCallback(() => {
    sendAction("SWING");
  }, [sendAction]);

  const continueTurn = useCallback(() => {
    sendAction("CONTINUE_TURN");
  }, [sendAction]);

  return {
    connected,
    gameState,
    events,
    error,
    sendAction,
    pitch,
    swing,
    continueTurn,
  };
}

