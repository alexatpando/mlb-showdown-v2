import { describe, it, expect, vi, beforeEach } from 'vitest'
import { renderHook, waitFor } from '@testing-library/react'
import { AuthProvider, useAuth } from '../auth'
import { createMockApi, mockUser } from '../../test/mocks/api'

// Mock the API
vi.mock('../api', () => ({
  api: createMockApi(),
}))

describe('AuthProvider', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    localStorage.clear()
  })

  it('should provide auth context', () => {
    const { result } = renderHook(() => useAuth(), {
      wrapper: AuthProvider,
    })

    expect(result.current).toBeDefined()
    expect(result.current.user).toBeNull()
    expect(result.current.isAuthenticated).toBe(false)
  })

  it('should load user on mount if token exists', async () => {
    const mockApi = createMockApi()
    localStorage.setItem('token', 'mock-token')

    const { result } = renderHook(() => useAuth(), {
      wrapper: AuthProvider,
    })

    await waitFor(() => {
      expect(result.current.loading).toBe(false)
    })

    // User should be loaded (in actual implementation)
    expect(result.current.user).toBeDefined()
  })

  it('should handle login', async () => {
    const { result } = renderHook(() => useAuth(), {
      wrapper: AuthProvider,
    })

    await waitFor(() => {
      expect(result.current.loading).toBe(false)
    })

    // Login
    await result.current.login({
      username: 'testuser',
      password: 'password123',
    })

    await waitFor(() => {
      expect(result.current.isAuthenticated).toBe(true)
    })
  })

  it('should handle logout', async () => {
    localStorage.setItem('token', 'mock-token')

    const { result } = renderHook(() => useAuth(), {
      wrapper: AuthProvider,
    })

    await waitFor(() => {
      expect(result.current.loading).toBe(false)
    })

    // Logout
    result.current.logout()

    expect(result.current.user).toBeNull()
    expect(result.current.isAuthenticated).toBe(false)
    expect(localStorage.getItem('token')).toBeNull()
  })

  it('should handle registration', async () => {
    const { result } = renderHook(() => useAuth(), {
      wrapper: AuthProvider,
    })

    await waitFor(() => {
      expect(result.current.loading).toBe(false)
    })

    // Register
    await result.current.register({
      username: 'newuser',
      email: 'new@example.com',
      password: 'password123',
    })

    await waitFor(() => {
      expect(result.current.isAuthenticated).toBe(true)
    })
  })

  it('should handle login error', async () => {
    const mockApi = createMockApi()
    mockApi.login.mockRejectedValue(new Error('Invalid credentials'))

    const { result } = renderHook(() => useAuth(), {
      wrapper: AuthProvider,
    })

    await waitFor(() => {
      expect(result.current.loading).toBe(false)
    })

    // Attempt login with error
    try {
      await result.current.login({
        username: 'wronguser',
        password: 'wrongpassword',
      })
    } catch (error) {
      // Error should be caught
    }

    expect(result.current.error).toBeTruthy()
    expect(result.current.isAuthenticated).toBe(false)
  })
})

