import type { AxiosInstance, InternalAxiosRequestConfig } from 'axios'
import {
  mockToken,
  mockUser,
  mockUsersByEmail,
  mockKOLs,
  mockCampaigns,
  mockCollaborations,
  mockCampaignReport,
  mockDashboardStats,
  mockMyFollowUps,
  mockAffiliates,
  mockCrawlerJobs,
  mockUsers,
} from './data'

// Track which user is logged in during this demo session
let currentDemoUser = mockUser

function delay(ms = 300): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms))
}

type RouteHandler = (url: string, config?: any) => unknown

const routes: { method: string; pattern: RegExp; handler: RouteHandler }[] = [
  {
    method: 'post',
    pattern: /\/auth\/login$/,
    handler: (_url, config) => {
      try {
        let email = '',
          password = ''
        const raw = config?.data || ''

        // Parse form data (URLSearchParams) or JSON
        if (typeof raw === 'string' && raw.includes('username=')) {
          const params = new URLSearchParams(raw)
          email = params.get('username') || ''
          password = params.get('password') || ''
        } else {
          const body = typeof raw === 'string' ? JSON.parse(raw) : raw
          email = body?.email || body?.username || ''
          password = body?.password || ''
        }

        const passwords: Record<string, string> = {
          'admin@kol-crm.com': 'admin123456',
          'kevin@kol-crm.com': 'password123',
          'ethan@kol-crm.com': 'password123',
          'sophia@kol-crm.com': 'password123',
        }

        if (!mockUsersByEmail[email] || passwords[email] !== password) {
          return { __AUTH_ERROR__: true }
        }

        currentDemoUser = mockUsersByEmail[email]
      } catch {
        return { __AUTH_ERROR__: true }
      }
      return mockToken
    },
  },
  { method: 'post', pattern: /\/auth\/refresh$/, handler: () => mockToken },
  { method: 'get', pattern: /\/auth\/me$/, handler: () => currentDemoUser },
  {
    method: 'get',
    pattern: /\/dashboard\/stats$/,
    handler: () => {
      const role = currentDemoUser?.role || 'admin'
      if (role === 'admin')
        return {
          my_kols: mockKOLs.length,
          pending: 18,
          in_progress: 25,
          completed: 10,
          total_kols: mockKOLs.length,
          crawl_jobs: 12,
        }
      if (role === 'regional_manager')
        return { my_kols: 45, pending: 8, in_progress: 12, completed: 5, total_kols: mockKOLs.length, crawl_jobs: 0 }
      if (role === 'bd_fulltime')
        return { my_kols: 18, pending: 5, in_progress: 8, completed: 3, total_kols: 0, crawl_jobs: 0 }
      return { my_kols: 6, pending: 2, in_progress: 3, completed: 1, total_kols: 0, crawl_jobs: 0 }
    },
  },
  {
    method: 'get',
    pattern: /\/dashboard\/my-followups$/,
    handler: () => {
      const role = currentDemoUser?.role || 'admin'
      if (role === 'admin') return mockMyFollowUps
      if (role === 'regional_manager') return mockMyFollowUps.slice(0, 5)
      if (role === 'bd_fulltime') return mockMyFollowUps.slice(0, 3)
      return mockMyFollowUps.slice(0, 2)
    },
  },
  {
    method: 'get',
    pattern: /\/kols$/,
    handler: () => ({ items: mockKOLs, total: mockKOLs.length, page: 1, page_size: 100 }),
  },
  {
    method: 'get',
    pattern: /\/kols\/([^/]+)$/,
    handler: (url) => {
      const id = url.match(/\/kols\/([^/]+)$/)?.[1]
      return mockKOLs.find((k) => k.id === id) || mockKOLs[0]
    },
  },
  {
    method: 'post',
    pattern: /\/kols$/,
    handler: (_url, config) => {
      const body = typeof config?.data === 'string' ? JSON.parse(config.data) : config?.data || {}
      const newId = 'k-new-' + Date.now()
      const newKol = {
        id: newId,
        name: body.name || 'New KOL',
        contact_person: body.contact_person || '',
        region_id: body.region_id || null,
        tags: body.tags || [],
        contact_info: body.contact_info || {},
        pricing: body.pricing || {},
        notes: body.notes || '',
        quality_score: null,
        source: 'manual',
        platforms: [],
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
      }
      mockKOLs.unshift(newKol)
      return newKol
    },
  },
  { method: 'patch', pattern: /\/kols\/([^/]+)$/, handler: () => mockKOLs[0] },
  { method: 'delete', pattern: /\/kols\/([^/]+)$/, handler: () => ({}) },
  {
    method: 'post',
    pattern: /\/kols\/([^/]+)\/platforms$/,
    handler: (url, config) => {
      const kolId = url.match(/\/kols\/([^/]+)\/platforms$/)?.[1] || ''
      const body = typeof config?.data === 'string' ? JSON.parse(config.data) : config?.data || {}
      const newPlatform = {
        id: 'p-new-' + Date.now(),
        kol_id: kolId,
        platform: body.platform || 'twitter',
        handle: (body.handle || '').replace(/^@/, ''),
        url: body.url || '',
        followers: 0,
        engagement_rate: 0,
        last_post_time: '',
        avg_views_7d: 0,
        avg_likes_7d: 0,
        avg_retweets_7d: 0,
        last_scraped_at: '',
        created_at: new Date().toISOString(),
        updated_at: null,
      }
      const kol = mockKOLs.find((k) => k.id === kolId)
      if (kol) kol.platforms.push(newPlatform as (typeof kol.platforms)[0])
      return newPlatform
    },
  },
  { method: 'get', pattern: /\/kols\/export$/, handler: () => new Blob(['demo']) },
  {
    method: 'get',
    pattern: /\/campaigns$/,
    handler: () => ({ items: mockCampaigns, total: mockCampaigns.length, page: 1, page_size: 20 }),
  },
  {
    method: 'get',
    pattern: /\/campaigns\/([^/]+)\/report$/,
    handler: () => ({ campaign: mockCampaigns[0], ...mockCampaignReport }),
  },
  {
    method: 'get',
    pattern: /\/campaigns\/([^/]+)$/,
    handler: (url) => {
      const id = url.match(/\/campaigns\/([^/]+)$/)?.[1]
      return mockCampaigns.find((c) => c.id === id) || mockCampaigns[0]
    },
  },
  { method: 'post', pattern: /\/campaigns$/, handler: () => mockCampaigns[0] },
  { method: 'patch', pattern: /\/campaigns\/([^/]+)$/, handler: () => mockCampaigns[0] },
  { method: 'delete', pattern: /\/campaigns\/([^/]+)$/, handler: () => ({}) },
  {
    method: 'get',
    pattern: /\/collaborations$/,
    handler: () => ({ items: mockCollaborations, total: mockCollaborations.length, page: 1, page_size: 20 }),
  },
  { method: 'get', pattern: /\/collaborations\/([^/]+)\/links$/, handler: () => [] },
  {
    method: 'get',
    pattern: /\/collaborations\/([^/]+)$/,
    handler: (url) => {
      const id = url.match(/\/collaborations\/([^/]+)$/)?.[1]
      return mockCollaborations.find((c) => c.id === id) || mockCollaborations[0]
    },
  },
  { method: 'post', pattern: /\/collaborations$/, handler: () => mockCollaborations[0] },
  { method: 'patch', pattern: /\/collaborations\/([^/]+)\/status$/, handler: () => mockCollaborations[0] },
  { method: 'patch', pattern: /\/collaborations\/([^/]+)$/, handler: () => mockCollaborations[0] },
  { method: 'post', pattern: /\/collaborations\/([^/]+)\/links$/, handler: () => mockCollaborations[0].links[0] },
  {
    method: 'get',
    pattern: /\/affiliates$/,
    handler: () => ({ items: mockAffiliates, total: mockAffiliates.length, page: 1, page_size: 20 }),
  },
  {
    method: 'get',
    pattern: /\/crawler\/jobs$/,
    handler: () => ({ items: mockCrawlerJobs, total: mockCrawlerJobs.length }),
  },
  { method: 'post', pattern: /\/crawler\/jobs$/, handler: () => mockCrawlerJobs[0] },
  { method: 'get', pattern: /\/admin\/users$/, handler: () => ({ items: mockUsers, total: mockUsers.length }) },
  { method: 'post', pattern: /\/admin\/users$/, handler: () => mockUsers[0] },
  { method: 'put', pattern: /\/admin\/users\/([^/]+)$/, handler: () => mockUsers[0] },
  { method: 'delete', pattern: /\/admin\/users\/([^/]+)$/, handler: () => ({}) },
]

export function setupMock(client: AxiosInstance) {
  client.interceptors.request.use(async (config) => {
    const url = config.url || ''
    const method = (config.method || 'get').toLowerCase()
    for (const route of routes) {
      if (route.method === method && route.pattern.test(url)) {
        await delay()
        const result = route.handler(url, config)
        // Handle auth errors (wrong credentials)
        if (result && typeof result === 'object' && '__AUTH_ERROR__' in result) {
          return Promise.reject({
            __MOCK__: true,
            response: {
              data: { detail: 'Incorrect email or password' },
              status: 401,
              statusText: 'Unauthorized',
              headers: {},
              config,
            },
          })
        }
        return Promise.reject({
          __MOCK__: true,
          response: { data: result, status: 200, statusText: 'OK', headers: {}, config },
        })
      }
    }
    return config
  })

  client.interceptors.response.use(
    (response) => response,
    (error) => (error?.__MOCK__ ? Promise.resolve(error.response) : Promise.reject(error)),
  )
}
