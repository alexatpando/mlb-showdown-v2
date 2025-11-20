# Frontend Architecture Guide

## Overview

The MLB Showdown V2 frontend is built with **Next.js 15** using the **App Router**, **TypeScript**, **Tailwind CSS**, and **Shadcn UI**. It provides a modern, responsive interface for browsing cards, building teams, and playing live games.

## Tech Stack

- **Next.js 15**: React framework with App Router
- **TypeScript**: Type-safe development
- **Tailwind CSS**: Utility-first styling
- **Shadcn UI**: High-quality component library
- **React Hooks**: State management
- **WebSocket API**: Real-time communication

## Project Structure

```
frontend/
├── app/                          # Next.js App Router
│   ├── layout.tsx               # Root layout
│   ├── page.tsx                 # Home page
│   ├── globals.css              # Global styles
│   │
│   ├── auth/                    # Authentication pages
│   │   ├── login/
│   │   │   └── page.tsx        # Login page
│   │   └── register/
│   │       └── page.tsx        # Registration page
│   │
│   ├── cards/                   # Card browsing
│   │   ├── page.tsx            # Card gallery
│   │   └── [id]/
│   │       └── page.tsx        # Card details
│   │
│   ├── teams/                   # Team management
│   │   ├── page.tsx            # Team list
│   │   ├── [id]/
│   │   │   └── page.tsx        # Team builder
│   │   └── import/
│   │       └── page.tsx        # Team import
│   │
│   └── games/                   # Game interface
│       ├── page.tsx            # Games list
│       ├── new/
│       │   └── page.tsx        # Create game
│       └── [id]/
│           └── page.tsx        # Game board
│
├── components/                   # React components
│   ├── ui/                      # Shadcn UI components
│   │   ├── button.tsx
│   │   ├── card.tsx
│   │   ├── input.tsx
│   │   ├── select.tsx
│   │   ├── badge.tsx
│   │   ├── alert.tsx
│   │   ├── skeleton.tsx
│   │   ├── scroll-area.tsx
│   │   └── ...
│   │
│   ├── Navigation.tsx           # App navigation
│   │
│   ├── cards/                   # Card components
│   │   ├── CardGrid.tsx        # Card gallery display
│   │   ├── CardFilters.tsx     # Filter controls
│   │   ├── SearchBar.tsx       # Search input
│   │   └── Pagination.tsx      # Page navigation
│   │
│   ├── teams/                   # Team components
│   │   ├── RosterDisplay.tsx   # Roster list
│   │   ├── CardSelector.tsx    # Card picker modal
│   │   ├── ValidationPanel.tsx # Team validation
│   │   ├── LineupBuilder.tsx   # Lineup editor
│   │   ├── TeamExport.tsx      # Export functionality
│   │   └── TeamImport.tsx      # Import functionality
│   │
│   └── game/                    # Game components
│       ├── Scoreboard.tsx       # Game score display
│       ├── BaseballDiamond.tsx  # Field visualization
│       ├── GameLog.tsx          # Event history
│       ├── LineupDisplay.tsx    # Batting order
│       ├── PitcherStatus.tsx    # Pitcher stats
│       └── DiceRoller.tsx       # Dice animation
│
├── lib/                         # Utilities and hooks
│   ├── api.ts                  # API client
│   ├── auth.tsx                # Auth context
│   ├── utils.ts                # Utility functions
│   ├── gameSocket.ts           # WebSocket client
│   └── hooks/
│       └── useGameSocket.ts    # WebSocket hook
│
├── public/                      # Static assets
│   ├── file.svg
│   ├── globe.svg
│   └── ...
│
├── test/                        # Test utilities
│   ├── setup.ts                # Test setup
│   ├── utils.tsx               # Test helpers
│   ├── README.md               # Testing guide
│   └── mocks/
│       └── api.ts              # API mocks
│
├── next.config.ts               # Next.js configuration
├── tailwind.config.ts           # Tailwind configuration
├── tsconfig.json                # TypeScript configuration
├── components.json              # Shadcn configuration
├── vitest.config.ts             # Test configuration
└── package.json                 # Dependencies
```

## Architectural Patterns

### 1. Next.js App Router

**File-based Routing:**
```
app/
├── page.tsx              → /
├── cards/
│   ├── page.tsx         → /cards
│   └── [id]/
│       └── page.tsx     → /cards/123
└── teams/
    └── page.tsx          → /teams
```

**Benefits:**
- Automatic code splitting
- Server components by default
- Built-in data fetching
- Nested layouts
- Parallel routes

### 2. Component Composition

**Shadcn UI Pattern:**
```tsx
// Composable, reusable components
<Card>
  <CardHeader>
    <CardTitle>Derek Jeter</CardTitle>
  </CardHeader>
  <CardContent>
    <Badge>Hitter</Badge>
    <p>Points: 460</p>
  </CardContent>
</Card>
```

**Benefits:**
- Copy/paste component ownership
- Full control over styling
- No runtime dependencies
- Easy customization

### 3. State Management

**React Hooks:**
```tsx
// Local state
const [cards, setCards] = useState<Card[]>([]);

// Memoized callbacks
const handleSearch = useCallback((query: string) => {
  setFilters(prev => ({ ...prev, search: query }));
}, []);

// Effects
useEffect(() => {
  fetchCards();
}, [filters]);
```

**Context for Global State:**
```tsx
// Auth context
const AuthContext = createContext<AuthContextType | null>(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState<User | null>(null);
  
  return (
    <AuthContext.Provider value={{ user, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

// Usage
const { user, login } = useAuth();
```

**Benefits:**
- Simple and predictable
- No external dependencies
- Built-in React features
- Easy to debug

### 4. API Communication

**Type-Safe API Client:**
```tsx
// lib/api.ts
export const api = {
  async getCards(filters?: CardFilters): Promise<CardListResponse> {
    const params = new URLSearchParams();
    if (filters?.search) params.append('search', filters.search);
    
    const res = await fetch(`${API_URL}/cards?${params}`, {
      headers: { 'Authorization': `Bearer ${getToken()}` }
    });
    
    if (!res.ok) throw new Error('Failed to fetch cards');
    return res.json();
  },
  
  async getCard(id: number): Promise<Card> {
    const res = await fetch(`${API_URL}/cards/${id}`);
    if (!res.ok) throw new Error('Card not found');
    return res.json();
  }
};
```

**Benefits:**
- Type safety with TypeScript
- Centralized error handling
- Automatic token injection
- Easy to mock for testing

### 5. Real-Time Communication

**WebSocket Client:**
```tsx
// lib/gameSocket.ts
export class GameSocketClient {
  private socket: WebSocket | null = null;
  private eventHandlers = new Map<string, Set<Function>>();
  
  connect(gameId: string) {
    this.socket = new WebSocket(`${WS_URL}/ws/games/${gameId}`);
    
    this.socket.onmessage = (event) => {
      const message = JSON.parse(event.data);
      this.emit(message.type, message.data);
    };
  }
  
  on(event: string, handler: Function) {
    if (!this.eventHandlers.has(event)) {
      this.eventHandlers.set(event, new Set());
    }
    this.eventHandlers.get(event)!.add(handler);
  }
  
  send(action: GameAction) {
    this.socket?.send(JSON.stringify(action));
  }
}
```

**React Hook:**
```tsx
// lib/hooks/useGameSocket.ts
export function useGameSocket(gameId: string) {
  const [gameState, setGameState] = useState<GameState | null>(null);
  const [socket] = useState(() => new GameSocketClient());
  
  useEffect(() => {
    socket.connect(gameId);
    socket.on('game_state_update', setGameState);
    
    return () => socket.disconnect();
  }, [gameId]);
  
  const sendAction = useCallback((action: GameAction) => {
    socket.send(action);
  }, [socket]);
  
  return { gameState, sendAction };
}
```

## Core Components

### 1. Authentication (`auth/`)

**AuthProvider** (`lib/auth.tsx`):
- Manages authentication state
- Provides login/register/logout functions
- Persists JWT token in localStorage
- Auto-loads user on mount

**Login/Register Pages:**
- Form validation
- Error handling
- Redirects after success
- Loading states

### 2. Card Browsing (`cards/`)

**CardGrid** (`components/cards/CardGrid.tsx`):
- Responsive grid layout
- Card image loading with skeleton
- Click to view details
- Hover effects

**CardFilters** (`components/cards/CardFilters.tsx`):
- Set selector
- Season filter
- Team filter
- Player type toggle
- Points range
- Command range

**SearchBar** (`components/cards/SearchBar.tsx`):
- Debounced search (500ms)
- Clear button
- Loading indicator
- Memoized callbacks to prevent re-renders

**Pagination** (`components/cards/Pagination.tsx`):
- Page navigation
- First/last page buttons
- Current page display
- Total results count

### 3. Team Building (`teams/`)

**RosterDisplay** (`components/teams/RosterDisplay.tsx`):
- Separate sections for hitters/pitchers
- Shows key stats (name, set, command, points)
- Badges for starter status
- Remove player button
- Empty state messaging

**CardSelector** (`components/teams/CardSelector.tsx`):
- Modal overlay
- Reuses card browsing components
- Shows remaining points
- Disables cards over budget
- Add to roster action

**LineupBuilder** (`components/teams/LineupBuilder.tsx`):
- Drag-and-drop batting order (@dnd-kit)
- Position assignment dropdowns
- Starting pitcher selection
- Visual numbering
- Save functionality

**ValidationPanel** (`components/teams/ValidationPanel.tsx`):
- Real-time validation
- Color-coded status (green/yellow/red)
- Error messages
- Warning messages
- Rule explanations

**TeamExport/Import**:
- JSON export with download
- Copy to clipboard
- File upload
- Validation of imported data

### 4. Live Gameplay (`games/`)

**Scoreboard** (`components/game/Scoreboard.tsx`):
- Inning-by-inning score display
- Current inning highlight
- Outs indicator
- Batting team highlight
- Final score display

**BaseballDiamond** (`components/game/BaseballDiamond.tsx`):
- SVG field visualization
- Animated base runners
- Position indicators
- Responsive sizing
- Runner highlighting

**GameLog** (`components/game/GameLog.tsx`):
- Scrollable event history
- Event type filtering
- Timestamp display
- Color-coded events
- Auto-scroll to latest

**LineupDisplay** (`components/game/LineupDisplay.tsx`):
- Current batting order
- Highlight current batter
- Show positions
- On-deck indicator
- Player stats

**PitcherStatus** (`components/game/PitcherStatus.tsx`):
- Current pitcher display
- IP tracking
- Fatigue indicator
- Pitch count
- Run tracking

**DiceRoller** (`components/game/DiceRoller.tsx`):
- Animated d20 roll
- Result display
- Roll history
- Sound effects (future)
- Disabled state handling

### 5. Navigation

**Navigation Component** (`components/Navigation.tsx`):
- Responsive header
- Auth-aware links
- User profile display
- Logout button
- Mobile menu (future)

## Styling Approach

### Tailwind CSS

**Utility-First Styling:**
```tsx
<div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-4 gap-4 p-4">
  <Card className="hover:shadow-lg transition-shadow">
    <CardContent className="p-4">
      <h3 className="text-lg font-bold">Derek Jeter</h3>
      <Badge variant="outline">Hitter</Badge>
    </CardContent>
  </Card>
</div>
```

**Benefits:**
- Fast development
- Consistent design
- Small bundle size
- Easy responsive design
- No CSS modules needed

### Shadcn UI

**Component Variants:**
```tsx
<Button variant="default">Primary</Button>
<Button variant="outline">Secondary</Button>
<Button variant="ghost">Tertiary</Button>
<Button size="sm">Small</Button>
<Button size="lg">Large</Button>
```

**Benefits:**
- Pre-built components
- Accessible by default
- Customizable with Tailwind
- No package dependencies
- Copy into your project

### Responsive Design

**Breakpoints:**
```tsx
// Tailwind breakpoints
sm: 640px   // tablet portrait
md: 768px   // tablet landscape
lg: 1024px  // laptop
xl: 1280px  // desktop
2xl: 1536px // large desktop

// Usage
className="grid-cols-1 md:grid-cols-3 lg:grid-cols-4"
```

## Performance Optimization

### 1. Code Splitting

**Automatic with Next.js:**
- Each route is a separate bundle
- Components lazy-loaded
- Shared code extracted
- Dynamic imports for large components

### 2. Memoization

**React.memo:**
```tsx
export const CardGrid = React.memo(({ cards }: CardGridProps) => {
  return (
    <div className="grid">
      {cards.map(card => <CardItem key={card.id} card={card} />)}
    </div>
  );
});
```

**useCallback:**
```tsx
const handleSearch = useCallback((query: string) => {
  setFilters(prev => ({ ...prev, search: query }));
}, []); // No dependencies - stable reference
```

**useMemo:**
```tsx
const filteredCards = useMemo(() => {
  return cards.filter(card => card.points >= minPoints);
}, [cards, minPoints]);
```

### 3. Image Optimization

**Next.js Image Component:**
```tsx
import Image from 'next/image';

<Image
  src={`${API_URL}/cards/${id}/image`}
  alt={card.name}
  width={300}
  height={420}
  loading="lazy"
  placeholder="blur"
/>
```

### 4. Debouncing

**Search Input:**
```tsx
useEffect(() => {
  const timer = setTimeout(() => {
    onSearch(value);
  }, 500);
  
  return () => clearTimeout(timer);
}, [value]);
```

## State Management Patterns

### Local Component State
```tsx
const [isOpen, setIsOpen] = useState(false);
const [loading, setLoading] = useState(false);
```

### Shared Context State
```tsx
const AuthContext = createContext<AuthContextType | null>(null);
const { user, login, logout } = useAuth();
```

### URL State
```tsx
const searchParams = useSearchParams();
const page = Number(searchParams.get('page')) || 1;

router.push(`/cards?page=${newPage}`);
```

### Server State (Future)
```tsx
// Using React Query or SWR
const { data, error, isLoading } = useQuery('cards', fetchCards);
```

## Testing

### Component Tests

**Vitest + React Testing Library:**
```tsx
import { render, screen, fireEvent } from '@/test/utils';
import { DiceRoller } from '../DiceRoller';

describe('DiceRoller', () => {
  it('calls onRoll when clicked', () => {
    const handleRoll = vi.fn();
    render(<DiceRoller onRoll={handleRoll} disabled={false} />);
    
    const button = screen.getByRole('button');
    fireEvent.click(button);
    
    expect(handleRoll).toHaveBeenCalledTimes(1);
  });
});
```

### API Mocking

```tsx
import { createMockApi } from '@/test/mocks/api';

const mockApi = createMockApi();
mockApi.getCards.mockResolvedValue({
  items: [mockCard1, mockCard2],
  total: 2
});
```

## Environment Configuration

**`.env.local`:**
```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api
NEXT_PUBLIC_WS_URL=ws://localhost:8000
```

**Access in code:**
```tsx
const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';
```

## Common Patterns

### Data Fetching
```tsx
const [data, setData] = useState<Data[]>([]);
const [loading, setLoading] = useState(true);
const [error, setError] = useState<string | null>(null);

useEffect(() => {
  setLoading(true);
  api.getData()
    .then(setData)
    .catch(err => setError(err.message))
    .finally(() => setLoading(false));
}, [filters]);
```

### Form Handling
```tsx
const [formData, setFormData] = useState({ name: '', email: '' });

const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
  setFormData(prev => ({
    ...prev,
    [e.target.name]: e.target.value
  }));
};

const handleSubmit = async (e: React.FormEvent) => {
  e.preventDefault();
  await api.submit(formData);
};
```

### Protected Routes
```tsx
export default function TeamPage() {
  const { user, loading } = useAuth();
  
  if (loading) return <div>Loading...</div>;
  if (!user) redirect('/auth/login');
  
  return <TeamBuilder />;
}
```

## Deployment

### Production Build
```bash
npm run build
npm run start
```

### Vercel Deployment
```bash
vercel
```

**Environment Variables:**
- Set `NEXT_PUBLIC_API_URL` in Vercel dashboard
- Set `NEXT_PUBLIC_WS_URL` for WebSocket endpoint

### Static Export (if needed)
```bash
npm run build
# Output in `out/` directory
```

## Best Practices

1. **TypeScript**: Use types for all props and state
2. **Component Size**: Keep components < 300 lines
3. **Memoization**: Use `useCallback` and `useMemo` wisely
4. **Accessibility**: Use semantic HTML and ARIA labels
5. **Error Handling**: Always handle loading and error states
6. **Testing**: Test critical user flows
7. **Code Splitting**: Lazy load heavy components
8. **Performance**: Monitor with React DevTools
9. **SEO**: Use Next.js metadata API
10. **Documentation**: Document complex components

## Troubleshooting

### Hydration Errors
- Check for browser-only code in server components
- Use `'use client'` directive when needed
- Ensure server/client HTML matches

### Re-rendering Issues
- Use React DevTools Profiler
- Check dependency arrays in hooks
- Memoize callbacks and values

### WebSocket Connection Issues
- Check WebSocket URL in environment variables
- Verify backend is running
- Check browser console for errors
- Test connection with `ws://` not `wss://` in dev

### Styling Not Applying
- Check Tailwind config includes all files
- Verify component is using correct class names
- Clear Next.js cache: `rm -rf .next`

## Additional Resources

- [Next.js Documentation](https://nextjs.org/docs)
- [React Documentation](https://react.dev/)
- [Tailwind CSS](https://tailwindcss.com/)
- [Shadcn UI](https://ui.shadcn.com/)
- [TypeScript Handbook](https://www.typescriptlang.org/docs/)

---

This frontend architecture provides a modern, performant, and maintainable foundation for the MLB Showdown V2 application with excellent developer experience and user interface.

