import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login as apiLogin, getMe, refresh as apiRefresh } from '@/api/auth'
import type { User, LoginPayload, Token } from '@/types/user'
import { UserRole } from '@/types/user'
import router from '@/router'

export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)
  const token = ref<string | null>(localStorage.getItem('access_token'))
  const refreshToken = ref<string | null>(localStorage.getItem('refresh_token'))
  const loading = ref(false)

  const isAuthenticated = computed(() => !!token.value)
  const isAdmin = computed(() => user.value?.role === UserRole.ADMIN)
  const isManager = computed(
    () => user.value?.role === UserRole.ADMIN || user.value?.role === UserRole.REGIONAL_MANAGER,
  )

  async function login(payload: LoginPayload) {
    loading.value = true
    try {
      const { data } = await apiLogin(payload)
      setToken(data)
      await fetchUser()
    } finally {
      loading.value = false
    }
  }

  function setToken(data: Token) {
    token.value = data.access_token
    refreshToken.value = data.refresh_token
    localStorage.setItem('access_token', data.access_token)
    localStorage.setItem('refresh_token', data.refresh_token)
  }

  async function fetchUser() {
    try {
      const { data } = await getMe()
      user.value = data
      localStorage.setItem('user', JSON.stringify(data))
    } catch {
      logout()
    }
  }

  async function refresh() {
    if (!refreshToken.value) {
      logout()
      return
    }
    try {
      const { data } = await apiRefresh(refreshToken.value)
      setToken(data)
    } catch {
      logout()
    }
  }

  function logout() {
    user.value = null
    token.value = null
    refreshToken.value = null
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    localStorage.removeItem('user')
    router.push('/login')
  }

  function restoreUser() {
    const stored = localStorage.getItem('user')
    if (stored) {
      try {
        user.value = JSON.parse(stored)
      } catch {
        user.value = null
      }
    }
  }

  // Restore user from localStorage on store creation
  restoreUser()

  return {
    user,
    token,
    refreshToken,
    loading,
    isAuthenticated,
    isAdmin,
    isManager,
    login,
    logout,
    fetchUser,
    refresh,
    restoreUser,
  }
})
