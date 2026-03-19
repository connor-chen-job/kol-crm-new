import { computed } from 'vue'
import { useAuthStore } from '@/stores/auth'

export function useAuth() {
  const store = useAuthStore()

  const user = computed(() => store.user)
  const isAuthenticated = computed(() => store.isAuthenticated)
  const isAdmin = computed(() => store.isAdmin)
  const isManager = computed(() => store.isManager)

  return {
    user,
    isAuthenticated,
    isAdmin,
    isManager,
    login: store.login,
    logout: store.logout,
    fetchUser: store.fetchUser,
  }
}
