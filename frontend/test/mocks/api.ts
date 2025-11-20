import { vi } from 'vitest'

// Mock API responses
export const mockUser = {
  id: 1,
  username: 'testuser',
  email: 'test@example.com',
  created_at: '2024-01-01T00:00:00Z',
}

export const mockCard = {
  id: 1,
  name: 'Test Player',
  player_type: 'HITTER',
  set_id: 1,
  command: 10,
  onbase: 8,
  points: 150,
  chart: {
    '1-2': 'SO',
    '3-4': 'GB',
    '5-6': 'FB',
    '7-8': 'BB',
    '9-10': '1B',
    '11-12': '1B+',
    '13-14': '2B',
    '15-16': '3B',
    '17-18': 'HR',
    '19-20': 'HR',
  },
  speed: 15,
  positions: ['SS', '2B'],
  season: 2001,
  team: 'NYY',
}

export const mockTeam = {
  id: 1,
  name: 'Test Team',
  owner_id: 1,
  total_points: 2500,
  roster_count: 15,
  created_at: '2024-01-01T00:00:00Z',
}

export const mockGame = {
  id: 1,
  game_id: 'game-123',
  home_team_id: 1,
  away_team_id: 2,
  status: 'IN_PROGRESS',
  game_mode: 'BASIC',
  created_at: '2024-01-01T00:00:00Z',
}

// Mock API client
export const createMockApi = () => ({
  // Auth methods
  login: vi.fn().mockResolvedValue({ access_token: 'mock-token', token_type: 'bearer' }),
  register: vi.fn().mockResolvedValue(mockUser),
  getCurrentUser: vi.fn().mockResolvedValue(mockUser),
  
  // Card methods
  getCards: vi.fn().mockResolvedValue({
    cards: [mockCard],
    total: 1,
    page: 1,
    per_page: 20,
  }),
  getCard: vi.fn().mockResolvedValue(mockCard),
  
  // Team methods
  getTeams: vi.fn().mockResolvedValue([mockTeam]),
  getTeam: vi.fn().mockResolvedValue(mockTeam),
  createTeam: vi.fn().mockResolvedValue(mockTeam),
  updateTeam: vi.fn().mockResolvedValue(mockTeam),
  deleteTeam: vi.fn().mockResolvedValue(undefined),
  
  // Game methods
  getGames: vi.fn().mockResolvedValue([mockGame]),
  getGame: vi.fn().mockResolvedValue(mockGame),
  createGame: vi.fn().mockResolvedValue(mockGame),
  
  // Token methods
  getToken: vi.fn().mockReturnValue('mock-token'),
  setToken: vi.fn(),
})

// Factory functions for creating test data
export const createTestCard = (overrides = {}) => ({
  ...mockCard,
  ...overrides,
})

export const createTestUser = (overrides = {}) => ({
  ...mockUser,
  ...overrides,
})

export const createTestTeam = (overrides = {}) => ({
  ...mockTeam,
  ...overrides,
})

export const createTestGame = (overrides = {}) => ({
  ...mockGame,
  ...overrides,
})

// Mock WebSocket
export class MockWebSocket {
  url: string
  onopen: ((event: Event) => void) | null = null
  onmessage: ((event: MessageEvent) => void) | null = null
  onerror: ((event: Event) => void) | null = null
  onclose: ((event: CloseEvent) => void) | null = null
  readyState: number = WebSocket.CONNECTING

  constructor(url: string) {
    this.url = url
    setTimeout(() => {
      this.readyState = WebSocket.OPEN
      this.onopen?.(new Event('open'))
    }, 0)
  }

  send(data: string) {
    // Mock send
  }

  close() {
    this.readyState = WebSocket.CLOSED
    this.onclose?.(new CloseEvent('close'))
  }

  // Helper to simulate receiving a message
  simulateMessage(data: any) {
    if (this.onmessage) {
      this.onmessage(new MessageEvent('message', { data: JSON.stringify(data) }))
    }
  }
}

// Replace global WebSocket with mock
export const mockWebSocket = () => {
  global.WebSocket = MockWebSocket as any
}

