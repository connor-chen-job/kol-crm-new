import axios from 'axios'
import router from '@/router'

const client = axios.create({
  baseURL: '/api/v1',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Enable mock data when no real backend is available
// In production with a real backend, remove this block
if (import.meta.env.VITE_DEMO === 'true' || import.meta.env.VITE_MOCK === 'true') {
  import('@/mock').then(({ setupMock }) => setupMock(client))
}

client.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error),
)

client.interceptors.response.use(
  (response) => response,
  async (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
      localStorage.removeItem('user')
      // Use path only (no query/hash) to prevent nested redirect chains
      const currentPath = router.currentRoute.value.path
      const query = currentPath !== '/login' ? { redirect: currentPath } : undefined
      router.push({ path: '/login', query })
    }
    return Promise.reject(error)
  },
)

export default client
