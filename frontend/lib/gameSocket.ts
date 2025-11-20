/**
 * WebSocket client for real-time game updates
 */

type GameEventHandler = (event: any) => void;
type ConnectionHandler = () => void;
type ErrorHandler = (error: Error) => void;

export class GameSocketClient {
  private ws: WebSocket | null = null;
  private gameId: string;
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 5;
  private reconnectDelay = 1000;
  private eventHandlers: Map<string, GameEventHandler[]> = new Map();
  private connectionHandlers: ConnectionHandler[] = [];
  private disconnectionHandlers: ConnectionHandler[] = [];
  private errorHandlers: ErrorHandler[] = [];
  private pingInterval: NodeJS.Timeout | null = null;
  private isDisconnecting = false;
  private shouldReconnect = true;

  constructor(gameId: string) {
    this.gameId = gameId;
  }

  connect(userId: number = 1): Promise<void> {
    // Don't connect if we're in the middle of disconnecting
    if (this.isDisconnecting) {
      return Promise.reject(new Error("Currently disconnecting"));
    }

    // Don't reconnect if we've explicitly disconnected
    if (!this.shouldReconnect) {
      return Promise.reject(new Error("Connection disabled"));
    }

    return new Promise((resolve, reject) => {
      try {
        const wsUrl = process.env.NEXT_PUBLIC_WS_URL || "ws://localhost:8000";
        const url = `${wsUrl}/ws/games/${this.gameId}?user_id=${userId}`;
        
        this.ws = new WebSocket(url);

        this.ws.onopen = () => {
          console.log(`WebSocket connected to game ${this.gameId}`);
          this.reconnectAttempts = 0;
          this.startPingInterval();
          this.connectionHandlers.forEach(handler => handler());
          resolve();
        };

        this.ws.onmessage = (event) => {
          try {
            const message = JSON.parse(event.data);
            this.handleMessage(message);
          } catch (error) {
            console.error("Failed to parse WebSocket message:", error);
          }
        };

        this.ws.onerror = (error) => {
          // Only log error if we're not in the middle of disconnecting (StrictMode cleanup)
          if (!this.isDisconnecting && this.shouldReconnect) {
            console.error("WebSocket error:", error);
          }
          this.errorHandlers.forEach(handler => handler(new Error("WebSocket error")));
        };

        this.ws.onclose = (event) => {
          // Only log if this wasn't an expected disconnect
          if (!this.isDisconnecting) {
            console.log("WebSocket disconnected", event.code, event.reason);
          }
          this.stopPingInterval();
          this.disconnectionHandlers.forEach(handler => handler());
          
          // Only attempt to reconnect if we should reconnect and haven't exceeded attempts
          if (this.shouldReconnect && this.reconnectAttempts < this.maxReconnectAttempts) {
            setTimeout(() => {
              this.reconnectAttempts++;
              console.log(`Reconnecting (attempt ${this.reconnectAttempts})...`);
              this.connect(userId);
            }, this.reconnectDelay * this.reconnectAttempts);
          }
        };
      } catch (error) {
        reject(error);
      }
    });
  }

  disconnect() {
    this.isDisconnecting = true;
    this.shouldReconnect = false; // Disable auto-reconnection
    this.stopPingInterval();
    
    if (this.ws) {
      // Only close if not already closing/closed
      if (this.ws.readyState === WebSocket.OPEN || this.ws.readyState === WebSocket.CONNECTING) {
        this.ws.close();
      }
      this.ws = null;
    }
    
    setTimeout(() => {
      this.isDisconnecting = false;
    }, 500);
  }

  private handleMessage(message: any) {
    const { type } = message;

    // Handle specific message types
    if (type === "game_state") {
      this.emit("game_state", message.data);
    } else if (type === "game_event") {
      this.emit("game_event", message.event);
      
      // Also emit specific event type
      const eventType = message.event.event_type;
      this.emit(eventType, message.event);
      
      // If this is a state update event, emit it specially
      if (eventType === "game_state_update") {
        this.emit("game_state_update", message.event);
      }
    } else if (type === "action_result") {
      this.emit("action_result", message.result);
      
      // If action result contains new game state, emit it
      if (message.result && message.result.game_state) {
        this.emit("game_state", message.result.game_state);
      }
    } else if (type === "error") {
      this.emit("error", message);
    } else if (type === "pong") {
      // Heartbeat response
    }
  }

  sendAction(actionType: string, parameters: any = {}) {
    if (!this.ws || this.ws.readyState !== WebSocket.OPEN) {
      throw new Error("WebSocket is not connected");
    }

    const message = {
      type: "action",
      action: {
        action_type: actionType,
        parameters,
      },
    };

    this.ws.send(JSON.stringify(message));
  }

  on(event: string, handler: GameEventHandler) {
    if (!this.eventHandlers.has(event)) {
      this.eventHandlers.set(event, []);
    }
    this.eventHandlers.get(event)!.push(handler);
  }

  off(event: string, handler: GameEventHandler) {
    const handlers = this.eventHandlers.get(event);
    if (handlers) {
      const index = handlers.indexOf(handler);
      if (index > -1) {
        handlers.splice(index, 1);
      }
    }
  }

  onConnect(handler: ConnectionHandler) {
    this.connectionHandlers.push(handler);
  }

  onDisconnect(handler: ConnectionHandler) {
    this.disconnectionHandlers.push(handler);
  }

  onError(handler: ErrorHandler) {
    this.errorHandlers.push(handler);
  }

  private emit(event: string, data: any) {
    const handlers = this.eventHandlers.get(event);
    if (handlers) {
      handlers.forEach(handler => handler(data));
    }
  }

  private startPingInterval() {
    this.pingInterval = setInterval(() => {
      if (this.ws && this.ws.readyState === WebSocket.OPEN) {
        this.ws.send(JSON.stringify({ type: "ping" }));
      }
    }, 30000); // Ping every 30 seconds
  }

  private stopPingInterval() {
    if (this.pingInterval) {
      clearInterval(this.pingInterval);
      this.pingInterval = null;
    }
  }

  isConnected(): boolean {
    return this.ws !== null && this.ws.readyState === WebSocket.OPEN;
  }
}

