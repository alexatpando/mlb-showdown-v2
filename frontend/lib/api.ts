/**
 * API client utilities for communicating with the MLB Showdown backend.
 */

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

export interface PlayerCardSummary {
  id: number;
  player_name: string;
  season: number;
  player_type: 'HITTER' | 'PITCHER';
  set_name: string;
  command: number;
  outs: number;
  points: number;
  speed?: number;
  positions?: string[];
  icons?: string[];
  image_url?: string;
}

export interface PlayerCard extends PlayerCardSummary {
  chart: Record<string, number>;
  fielding?: Record<string, number>;
  ip?: number;
  real_stats?: Record<string, any>;
  projected_stats?: Record<string, any>;
  accuracy_score?: number;
  universal_player: UniversalPlayer;
  card_set: CardSet;
}

export interface UniversalPlayer {
  id: number;
  name: string;
  baseball_ref_id?: string;
  birth_date?: string;
  birth_city?: string;
  birth_country?: string;
  height?: string;
  weight?: number;
  bats?: string;
  throws?: string;
  mlb_debut?: string;
  final_game?: string;
  photo_url?: string;
}

export interface CardSet {
  id: number;
  name: string;
  year?: number;
  description?: string;
  is_expanded: boolean;
  chart_max: number;
}

export interface Team {
  id: number;
  name: string;
  abbreviation: string;
  city?: string;
  primary_color?: string;
  secondary_color?: string;
  logo_url?: string;
  league?: string;
  division?: string;
}

export interface PaginatedPlayerCards {
  items: PlayerCardSummary[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

export interface CardFilters {
  search?: string;
  set_id?: number;
  season?: number;
  player_type?: 'HITTER' | 'PITCHER';
  team_abbreviation?: string;
  min_points?: number;
  max_points?: number;
  min_command?: number;
  max_command?: number;
  page?: number;
  page_size?: number;
}

// Authentication types
export interface UserCreate {
  username: string;
  email: string;
  password: string;
}

export interface UserLogin {
  username: string;
  password: string;
}

export interface User {
  id: number;
  username: string;
  email: string;
  created_at: string;
  updated_at: string;
}

export interface Token {
  access_token: string;
  token_type: string;
}

// Team Building types
export interface ShowdownTeam {
  id: number;
  name: string;
  description?: string;
  user_id: number;
  total_points: number;
  player_count: number;
  is_valid: boolean;
  team_metadata?: Record<string, any>;
  created_at: string;
  updated_at: string;
}

export interface TeamPlayer {
  id: number;
  showdown_team_id: number;
  player_card_id: number;
  batting_order?: number;
  position?: string;
  is_starter: boolean;
  created_at: string;
}

export interface TeamPlayerWithCard extends TeamPlayer {
  player_card: PlayerCardSummary;
}

export interface ShowdownTeamWithRoster extends ShowdownTeam {
  team_players: TeamPlayerWithCard[];
}

export interface ShowdownTeamCreate {
  name: string;
  description?: string;
}

export interface TeamPlayerCreate {
  player_card_id: number;
  batting_order?: number;
  position?: string;
  is_starter?: boolean;
}

export interface TeamPlayerUpdate {
  batting_order?: number;
  position?: string;
  is_starter?: boolean;
}

export interface TeamValidation {
  is_valid: boolean;
  errors: string[];
  warnings: string[];
  total_points: number;
  player_count: number;
}

export interface TeamExport {
  team: ShowdownTeam;
  roster: Array<{
    player_card_id: number;
    player_name: string;
    batting_order?: number;
    position?: string;
    is_starter: boolean;
  }>;
}

export interface TeamImport {
  team_name: string;
  description?: string;
  player_card_ids: number[];
  lineup_data?: Record<string, any>;
}

class ApiClient {
  private baseUrl: string;
  private token: string | null = null;

  constructor(baseUrl: string = API_URL) {
    this.baseUrl = baseUrl;
    // Load token from localStorage if available
    if (typeof window !== 'undefined') {
      this.token = localStorage.getItem('access_token');
    }
  }

  setToken(token: string | null) {
    this.token = token;
    if (typeof window !== 'undefined') {
      if (token) {
        localStorage.setItem('access_token', token);
      } else {
        localStorage.removeItem('access_token');
      }
    }
  }

  getToken(): string | null {
    return this.token;
  }

  private async fetch<T>(path: string, options?: RequestInit): Promise<T> {
    const url = `${this.baseUrl}${path}`;
    
    const headers: HeadersInit = {
      'Content-Type': 'application/json',
      ...options?.headers,
    };

    // Add authorization header if token exists
    if (this.token) {
      headers['Authorization'] = `Bearer ${this.token}`;
    }
    
    const response = await fetch(url, {
      ...options,
      headers,
    });

    if (!response.ok) {
      if (response.status === 401) {
        // Clear token on 401 Unauthorized
        this.setToken(null);
        if (typeof window !== 'undefined') {
          window.location.href = '/auth/login';
        }
      }
      const error = await response.json().catch(() => ({ detail: response.statusText }));
      throw new Error(error.detail || `API error: ${response.statusText}`);
    }

    return response.json();
  }

  // Card endpoints
  async getCards(filters?: CardFilters): Promise<PaginatedPlayerCards> {
    const params = new URLSearchParams();
    
    if (filters) {
      Object.entries(filters).forEach(([key, value]) => {
        if (value !== undefined && value !== null) {
          params.append(key, String(value));
        }
      });
    }

    const queryString = params.toString();
    const path = `/cards${queryString ? `?${queryString}` : ''}`;
    
    return this.fetch<PaginatedPlayerCards>(path);
  }

  async getCard(cardId: number): Promise<PlayerCard> {
    return this.fetch<PlayerCard>(`/cards/${cardId}`);
  }

  // Card Set endpoints
  async getCardSets(): Promise<CardSet[]> {
    return this.fetch<CardSet[]>('/sets');
  }

  async getCardSet(setId: number): Promise<CardSet> {
    return this.fetch<CardSet>(`/sets/${setId}`);
  }

  // Team metadata endpoints (MLB teams, not user teams)
  async getTeams(): Promise<Team[]> {
    return this.fetch<Team[]>('/teams-meta');
  }

  async getTeam(teamId: number): Promise<Team> {
    return this.fetch<Team>(`/teams-meta/${teamId}`);
  }

  async getTeamByAbbreviation(abbreviation: string): Promise<Team> {
    return this.fetch<Team>(`/teams-meta/by-abbreviation/${abbreviation}`);
  }

  // Authentication endpoints
  async register(userData: UserCreate): Promise<User> {
    return this.fetch<User>('/auth/register', {
      method: 'POST',
      body: JSON.stringify(userData),
    });
  }

  async login(credentials: UserLogin): Promise<Token> {
    // OAuth2PasswordRequestForm expects form data
    const formData = new URLSearchParams();
    formData.append('username', credentials.username);
    formData.append('password', credentials.password);

    const response = await fetch(`${this.baseUrl}/auth/login`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
      body: formData,
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: response.statusText }));
      throw new Error(error.detail || 'Login failed');
    }

    const token = await response.json();
    this.setToken(token.access_token);
    return token;
  }

  async logout(): Promise<void> {
    this.setToken(null);
  }

  async getCurrentUser(): Promise<User> {
    return this.fetch<User>('/auth/me');
  }

  // Team Building endpoints
  async getUserTeams(): Promise<ShowdownTeam[]> {
    return this.fetch<ShowdownTeam[]>('/teams');
  }

  async createTeam(teamData: ShowdownTeamCreate): Promise<ShowdownTeam> {
    return this.fetch<ShowdownTeam>('/teams', {
      method: 'POST',
      body: JSON.stringify(teamData),
    });
  }

  async getTeamWithRoster(teamId: number): Promise<ShowdownTeamWithRoster> {
    return this.fetch<ShowdownTeamWithRoster>(`/teams/${teamId}`);
  }

  async updateTeam(teamId: number, teamData: ShowdownTeamCreate): Promise<ShowdownTeam> {
    return this.fetch<ShowdownTeam>(`/teams/${teamId}`, {
      method: 'PUT',
      body: JSON.stringify(teamData),
    });
  }

  async deleteTeam(teamId: number): Promise<void> {
    await this.fetch(`/teams/${teamId}`, {
      method: 'DELETE',
    });
  }

  async addPlayerToTeam(teamId: number, playerData: TeamPlayerCreate): Promise<TeamPlayerWithCard> {
    return this.fetch<TeamPlayerWithCard>(`/teams/${teamId}/players`, {
      method: 'POST',
      body: JSON.stringify(playerData),
    });
  }

  async removePlayerFromTeam(teamId: number, cardId: number): Promise<void> {
    await this.fetch(`/teams/${teamId}/players/${cardId}`, {
      method: 'DELETE',
    });
  }

  async updatePlayerLineup(
    teamId: number,
    cardId: number,
    updates: TeamPlayerUpdate
  ): Promise<TeamPlayerWithCard> {
    return this.fetch<TeamPlayerWithCard>(`/teams/${teamId}/players/${cardId}`, {
      method: 'PUT',
      body: JSON.stringify(updates),
    });
  }

  async validateTeam(teamId: number): Promise<TeamValidation> {
    return this.fetch<TeamValidation>(`/teams/${teamId}/validate`);
  }

  async exportTeam(teamId: number): Promise<TeamExport> {
    return this.fetch<TeamExport>(`/teams/${teamId}/export`);
  }

  async importTeam(teamData: TeamImport): Promise<ShowdownTeam> {
    return this.fetch<ShowdownTeam>('/teams/import', {
      method: 'POST',
      body: JSON.stringify(teamData),
    });
  }

  // Game endpoints
  async getGames(status?: string): Promise<any[]> {
    const params = status ? `?status=${status}` : '';
    return this.fetch<any[]>(`/games${params}`);
  }

  async getGame(gameId: string): Promise<any> {
    return this.fetch<any>(`/games/${gameId}`);
  }

  async getGameState(gameId: string): Promise<any> {
    return this.fetch<any>(`/games/${gameId}/state`);
  }

  async createGame(gameData: { home_team_id: number; away_team_id: number; game_mode: string }): Promise<any> {
    return this.fetch<any>('/games/', {
      method: 'POST',
      body: JSON.stringify(gameData),
    });
  }

  async startGame(gameId: string): Promise<any> {
    return this.fetch<any>(`/games/${gameId}/start`, {
      method: 'POST',
    });
  }

  async executeGameAction(gameId: string, actionType: string, parameters: any = {}): Promise<any> {
    return this.fetch<any>(`/games/${gameId}/actions`, {
      method: 'POST',
      body: JSON.stringify({ action_type: actionType, parameters }),
    });
  }

  async getGameEvents(gameId: string, limit?: number): Promise<any[]> {
    const params = limit ? `?limit=${limit}` : '';
    return this.fetch<any[]>(`/games/${gameId}/events${params}`);
  }

  async deleteGame(gameId: string): Promise<void> {
    await this.fetch(`/games/${gameId}`, {
      method: 'DELETE',
    });
  }

  // DynamoDB Record Management endpoints
  async getDynamoRecord(pk: string, sk: string): Promise<any> {
    const params = new URLSearchParams({ pk, sk });
    return this.fetch<any>(`/record?${params.toString()}`);
  }

  async updateDynamoRecord(
    pk: string,
    sk: string,
    data: any,
    oldPk?: string,
    oldSk?: string
  ): Promise<any> {
    const body: any = {
      PK: pk,
      SK: sk,
      ...data,
    };
    if (oldPk && oldSk) {
      body.oldPk = oldPk;
      body.oldSk = oldSk;
    }
    return this.fetch<any>('/records', {
      method: 'PUT',
      body: JSON.stringify(body),
    });
  }

  async createDynamoRecord(data: any): Promise<any> {
    return this.fetch<any>('/records', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }
}

// Export singleton instance
export const api = new ApiClient();

