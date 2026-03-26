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

// Response interceptor — handle 401 but NOT for mock responses or login
client.interceptors.response.use(
  (response) => response,
  async (error) => {
    // Let mock interceptor handle __MOCK__ errors first
    if (error?.__MOCK__) {
      return Promise.reject(error)
    }

    if (error.response?.status === 401) {
      const url = error.config?.url || ''
      if (!url.includes('/auth/login')) {
        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')
        localStorage.removeItem('user')
        router.push({ path: '/login', query: { redirect: router.currentRoute.value.fullPath } })
      }
    }
    return Promise.reject(error)
  },
)

export default client
