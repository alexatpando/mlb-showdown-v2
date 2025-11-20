# Frontend Testing Guide

This directory contains all tests for the MLB Showdown frontend application.

## Running Tests

### Run all tests
```bash
cd frontend
npm test
```

### Run in watch mode (recommended during development)
```bash
npm run test:watch
```

### Run with coverage report
```bash
npm run test:coverage
```

### Run tests with UI (interactive)
```bash
npm run test:ui
```

### Run specific test file
```bash
npm test -- auth.test.tsx
```

### Run tests matching a pattern
```bash
npm test -- --grep "DiceRoller"
```

## Test Structure

```
test/
├── setup.ts                  # Global test setup
├── utils.tsx                 # Custom render utilities
├── mocks/
│   └── api.ts               # Mock API responses and clients
└── README.md                # This file

Frontend tests are colocated with components:
├── lib/__tests__/           # Library/utility tests
│   └── auth.test.tsx
├── components/
│   ├── game/__tests__/      # Game component tests
│   │   ├── DiceRoller.test.tsx
│   │   ├── Scoreboard.test.tsx
│   │   ├── BaseballDiamond.test.tsx
│   │   └── GameLog.test.tsx
│   ├── teams/__tests__/     # Team building component tests
│   │   ├── LineupBuilder.test.tsx
│   │   ├── CardSelector.test.tsx
│   │   └── ValidationPanel.test.tsx
│   └── __tests__/           # Shared component tests
│       └── Navigation.test.tsx
```

## Coverage Requirements

### Critical Paths (80%+ coverage required)
- `lib/auth.tsx` - Authentication context and hooks
- `lib/hooks/useGameSocket.ts` - WebSocket game connection
- `components/game/` - All game components (DiceRoller, Scoreboard, etc.)

### Standard Coverage (60%+ overall)
- All other components and utilities

### Checking Coverage
```bash
# Generate HTML coverage report
npm run test:coverage
open coverage/index.html

# Check coverage summary in terminal
npm run test:coverage -- --reporter=text-summary
```

## Writing Tests

### Basic Component Test

```tsx
import { describe, it, expect } from 'vitest'
import { render, screen } from '@/test/utils'
import MyComponent from '../MyComponent'

describe('MyComponent', () => {
  it('should render correctly', () => {
    render(<MyComponent />)
    expect(screen.getByText('Hello')).toBeInTheDocument()
  })
})
```

### Testing with User Interactions

```tsx
import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@/test/utils'
import userEvent from '@testing-library/user-event'
import Button from '../Button'

describe('Button', () => {
  it('should call onClick when clicked', async () => {
    const handleClick = vi.fn()
    const user = userEvent.setup()
    
    render(<Button onClick={handleClick}>Click me</Button>)
    
    await user.click(screen.getByRole('button'))
    
    expect(handleClick).toHaveBeenCalledTimes(1)
  })
})
```

### Testing with Auth Context

```tsx
import { render, screen } from '@/test/utils'
import { useAuth } from '@/lib/auth'
import ProtectedComponent from '../ProtectedComponent'

describe('ProtectedComponent', () => {
  it('should render when authenticated', () => {
    // Custom render includes AuthProvider
    render(<ProtectedComponent />)
    
    // Test component behavior
    expect(screen.getByText('Protected Content')).toBeInTheDocument()
  })
})
```

### Mocking API Calls

```tsx
import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, waitFor } from '@/test/utils'
import { createMockApi } from '@/test/mocks/api'
import CardList from '../CardList'

// Mock the API module
vi.mock('@/lib/api', () => ({
  api: createMockApi(),
}))

describe('CardList', () => {
  it('should load and display cards', async () => {
    render(<CardList />)
    
    // Wait for cards to load
    await waitFor(() => {
      expect(screen.getByText('Test Player')).toBeInTheDocument()
    })
  })
})
```

### Testing Async Components

```tsx
import { describe, it, expect } from 'vitest'
import { render, screen, waitFor } from '@/test/utils'
import AsyncComponent from '../AsyncComponent'

describe('AsyncComponent', () => {
  it('should show loading state then content', async () => {
    render(<AsyncComponent />)
    
    // Check loading state
    expect(screen.getByText(/loading/i)).toBeInTheDocument()
    
    // Wait for content to load
    await waitFor(() => {
      expect(screen.getByText('Content')).toBeInTheDocument()
    })
  })
})
```

### Testing Forms

```tsx
import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@/test/utils'
import userEvent from '@testing-library/user-event'
import LoginForm from '../LoginForm'

describe('LoginForm', () => {
  it('should submit form with credentials', async () => {
    const handleSubmit = vi.fn()
    const user = userEvent.setup()
    
    render(<LoginForm onSubmit={handleSubmit} />)
    
    // Fill in form
    await user.type(screen.getByLabelText(/username/i), 'testuser')
    await user.type(screen.getByLabelText(/password/i), 'password123')
    
    // Submit
    await user.click(screen.getByRole('button', { name: /login/i }))
    
    // Check submission
    expect(handleSubmit).toHaveBeenCalledWith({
      username: 'testuser',
      password: 'password123',
    })
  })
  
  it('should show validation errors', async () => {
    const user = userEvent.setup()
    
    render(<LoginForm onSubmit={vi.fn()} />)
    
    // Submit without filling in form
    await user.click(screen.getByRole('button', { name: /login/i }))
    
    // Check for error messages
    expect(screen.getByText(/username is required/i)).toBeInTheDocument()
  })
})
```

### Testing WebSocket Components

```tsx
import { describe, it, expect, beforeEach } from 'vitest'
import { render, screen, waitFor } from '@/test/utils'
import { MockWebSocket, mockWebSocket } from '@/test/mocks/api'
import GameComponent from '../GameComponent'

describe('GameComponent', () => {
  beforeEach(() => {
    mockWebSocket()
  })
  
  it('should connect to game WebSocket', async () => {
    render(<GameComponent gameId="game-123" />)
    
    await waitFor(() => {
      expect(screen.getByText(/connected/i)).toBeInTheDocument()
    })
  })
  
  it('should handle incoming game events', async () => {
    render(<GameComponent gameId="game-123" />)
    
    // Get WebSocket instance and simulate message
    const ws = new MockWebSocket('ws://localhost:8000/ws/game/game-123')
    ws.simulateMessage({ type: 'ROLL', data: { roll: 15 } })
    
    await waitFor(() => {
      expect(screen.getByText('15')).toBeInTheDocument()
    })
  })
})
```

## Testing Utilities

### Custom Render

Use the custom `render` function from `test/utils.tsx` which includes all necessary providers:

```tsx
import { render } from '@/test/utils'
```

### Query Methods

- `getByText` - Find element by text content
- `getByRole` - Find by ARIA role (button, heading, etc.)
- `getByLabelText` - Find form element by label
- `getByTestId` - Find by data-testid attribute
- `queryBy...` - Same as getBy but returns null instead of throwing
- `findBy...` - Async version that waits for element

### Assertions

Common assertions with jest-dom:
- `toBeInTheDocument()` - Element exists in DOM
- `toBeVisible()` - Element is visible
- `toHaveTextContent(text)` - Element contains text
- `toHaveAttribute(attr, value)` - Element has attribute
- `toHaveClass(className)` - Element has CSS class
- `toBeDisabled()` - Element is disabled
- `toBeChecked()` - Checkbox/radio is checked

## Mocking

### Mock Functions
```tsx
import { vi } from 'vitest'

const mockFn = vi.fn()
mockFn.mockReturnValue('value')
mockFn.mockResolvedValue('async value')
mockFn.mockRejectedValue(new Error('error'))
```

### Mock Modules
```tsx
vi.mock('@/lib/api', () => ({
  api: {
    getCards: vi.fn().mockResolvedValue([]),
  },
}))
```

### Spy on Functions
```tsx
const spy = vi.spyOn(object, 'method')
spy.mockImplementation(() => 'mocked')
```

## Best Practices

1. **Use Semantic Queries**: Prefer `getByRole`, `getByLabelText` over `getByTestId`
2. **Wait for Async Operations**: Use `waitFor`, `findBy` for async updates
3. **Test User Behavior**: Test what users see and do, not implementation details
4. **Keep Tests Simple**: One concept per test
5. **Use Factories**: Create reusable test data with factories in `mocks/api.ts`
6. **Mock External Dependencies**: API calls, WebSockets, third-party libraries
7. **Test Accessibility**: Use proper roles and labels
8. **Avoid Implementation Details**: Don't test internal state or private methods

## Common Issues

### Tests Hanging
- Check for missing `await` on async operations
- Make sure all promises are resolved/rejected in mocks

### Element Not Found
- Use `findBy` for async rendering
- Check if element is conditionally rendered
- Verify correct query method (role vs text vs label)

### Mock Not Working
- Ensure mock is defined before import
- Use `vi.clearAllMocks()` in `beforeEach`
- Check mock module path is correct

### Type Errors
- Add `/// <reference types="vitest/globals" />` if needed
- Install `@types` packages for third-party libraries

## Resources

- [Vitest Documentation](https://vitest.dev/)
- [React Testing Library](https://testing-library.com/react)
- [Testing Library Queries](https://testing-library.com/docs/queries/about)
- [jest-dom Matchers](https://github.com/testing-library/jest-dom)
- [Common Testing Mistakes](https://kentcdodds.com/blog/common-mistakes-with-react-testing-library)

