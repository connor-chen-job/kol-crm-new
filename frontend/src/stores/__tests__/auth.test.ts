import { describe, it, expect, beforeEach, vi } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import { useAuthStore } from '@/stores/auth'
import { UserRole } from '@/types/user'

// Mock vue-router
vi.mock('vue-router', () => ({
  createRouter: vi.fn(),
  createWebHistory: vi.fn(),
}))

// Mock router
vi.mock('@/router', () => ({
  default: { push: vi.fn() },
}))

// Mock API calls
vi.mock('@/api/auth', () => ({
  login: vi.fn(),
  getMe: vi.fn(),
  refresh: vi.fn(),
}))

describe('Auth Store', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    localStorage.clear()
  })

  it('initializes as unauthenticated', () => {
    const store = useAuthStore()
    expect(store.isAuthenticated).toBe(false)
    expect(store.user).toBeNull()
    expect(store.isAdmin).toBe(false)
  })

  it('isAdmin returns true for admin role', () => {
    const store = useAuthStore()
    store.user = {
      id: '1',
      email: 'admin@test.com',
      full_name: 'Admin',
      role: UserRole.ADMIN,
      is_active: true,
      created_at: '',
      updated_at: '',
    }
    expect(store.isAdmin).toBe(true)
    expect(store.isManager).toBe(true)
  })

  it('isManager returns true for regional_manager', () => {
    const store = useAuthStore()
    store.user = {
      id: '2',
      email: 'mgr@test.com',
      full_name: 'Manager',
      role: UserRole.REGIONAL_MANAGER,
      is_active: true,
      created_at: '',
      updated_at: '',
    }
    expect(store.isAdmin).toBe(false)
    expect(store.isManager).toBe(true)
  })

  it('isManager returns false for bd_fulltime', () => {
    const store = useAuthStore()
    store.user = {
      id: '3',
      email: 'bd@test.com',
      full_name: 'BD',
      role: UserRole.BD_FULLTIME,
      is_active: true,
      created_at: '',
      updated_at: '',
    }
    expect(store.isAdmin).toBe(false)
    expect(store.isManager).toBe(false)
  })

  it('logout clears all state', () => {
    const store = useAuthStore()
    // Set some state
    store.token = 'test-token'
    store.refreshToken = 'test-refresh'
    localStorage.setItem('access_token', 'test-token')
    localStorage.setItem('refresh_token', 'test-refresh')
    localStorage.setItem('user', '{}')

    store.logout()

    expect(store.token).toBeNull()
    expect(store.refreshToken).toBeNull()
    expect(store.user).toBeNull()
    expect(localStorage.getItem('access_token')).toBeNull()
    expect(localStorage.getItem('refresh_token')).toBeNull()
    expect(localStorage.getItem('user')).toBeNull()
  })

  it('restoreUser recovers from valid localStorage', () => {
    const userData = {
      id: '1',
      email: 'test@test.com',
      full_name: 'Test',
      role: UserRole.ADMIN,
      is_active: true,
      created_at: '',
      updated_at: '',
    }
    localStorage.setItem('user', JSON.stringify(userData))

    const store = useAuthStore()
    // restoreUser is called in store creation
    expect(store.user).toEqual(userData)
  })

  it('restoreUser handles corrupted localStorage gracefully', () => {
    localStorage.setItem('user', 'not-valid-json{{{')

    const store = useAuthStore()
    expect(store.user).toBeNull()
  })
})
