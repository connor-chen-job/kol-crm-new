import type { AxiosInstance, InternalAxiosRequestConfig } from 'axios'
import {
  mockToken, mockUser, mockKOLs, mockCampaigns, mockCollaborations,
  mockCampaignReport, mockDashboardStats, mockRecentActivities,
  mockAffiliates, mockCrawlerJobs, mockUsers,
} from './data'

function delay(ms = 300): Promise<void> {
  return new Promise(resolve => setTimeout(resolve, ms))
}

type RouteHandler = (url: string) => unknown

const routes: { method: string; pattern: RegExp; handler: RouteHandler }[] = [
  { method: 'post', pattern: /\/auth\/login$/, handler: () => mockToken },
  { method: 'post', pattern: /\/auth\/refresh$/, handler: () => mockToken },
  { method: 'get', pattern: /\/auth\/me$/, handler: () => mockUser },
  { method: 'get', pattern: /\/dashboard\/stats$/, handler: () => mockDashboardStats },
  { method: 'get', pattern: /\/dashboard\/recent-activities$/, handler: () => mockRecentActivities },
  { method: 'get', pattern: /\/kols$/, handler: () => ({ items: mockKOLs, total: mockKOLs.length, page: 1, page_size: 20 }) },
  { method: 'get', pattern: /\/kols\/([^/]+)$/, handler: (url) => { const id = url.match(/\/kols\/([^/]+)$/)?.[1]; return mockKOLs.find(k => k.id === id) || mockKOLs[0] } },
  { method: 'post', pattern: /\/kols$/, handler: () => mockKOLs[0] },
  { method: 'patch', pattern: /\/kols\/([^/]+)$/, handler: () => mockKOLs[0] },
  { method: 'delete', pattern: /\/kols\/([^/]+)$/, handler: () => ({}) },
  { method: 'post', pattern: /\/kols\/([^/]+)\/platforms$/, handler: () => mockKOLs[0].platforms[0] },
  { method: 'get', pattern: /\/kols\/export$/, handler: () => new Blob(['demo']) },
  { method: 'get', pattern: /\/campaigns$/, handler: () => ({ items: mockCampaigns, total: mockCampaigns.length, page: 1, page_size: 20 }) },
  { method: 'get', pattern: /\/campaigns\/([^/]+)\/report$/, handler: () => ({ campaign: mockCampaigns[0], ...mockCampaignReport }) },
  { method: 'get', pattern: /\/campaigns\/([^/]+)$/, handler: (url) => { const id = url.match(/\/campaigns\/([^/]+)$/)?.[1]; return mockCampaigns.find(c => c.id === id) || mockCampaigns[0] } },
  { method: 'post', pattern: /\/campaigns$/, handler: () => mockCampaigns[0] },
  { method: 'patch', pattern: /\/campaigns\/([^/]+)$/, handler: () => mockCampaigns[0] },
  { method: 'delete', pattern: /\/campaigns\/([^/]+)$/, handler: () => ({}) },
  { method: 'get', pattern: /\/collaborations$/, handler: () => ({ items: mockCollaborations, total: mockCollaborations.length, page: 1, page_size: 20 }) },
  { method: 'get', pattern: /\/collaborations\/([^/]+)\/links$/, handler: () => [] },
  { method: 'get', pattern: /\/collaborations\/([^/]+)$/, handler: (url) => { const id = url.match(/\/collaborations\/([^/]+)$/)?.[1]; return mockCollaborations.find(c => c.id === id) || mockCollaborations[0] } },
  { method: 'post', pattern: /\/collaborations$/, handler: () => mockCollaborations[0] },
  { method: 'patch', pattern: /\/collaborations\/([^/]+)\/status$/, handler: () => mockCollaborations[0] },
  { method: 'patch', pattern: /\/collaborations\/([^/]+)$/, handler: () => mockCollaborations[0] },
  { method: 'post', pattern: /\/collaborations\/([^/]+)\/links$/, handler: () => mockCollaborations[0].links[0] },
  { method: 'get', pattern: /\/affiliates$/, handler: () => ({ items: mockAffiliates, total: mockAffiliates.length, page: 1, page_size: 20 }) },
  { method: 'get', pattern: /\/crawler\/jobs$/, handler: () => ({ items: mockCrawlerJobs, total: mockCrawlerJobs.length }) },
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
        return Promise.reject({ __MOCK__: true, response: { data: route.handler(url), status: 200, statusText: 'OK', headers: {}, config } })
      }
    }
    return config
  })

  client.interceptors.response.use(
    (response) => response,
    (error) => error?.__MOCK__ ? Promise.resolve(error.response) : Promise.reject(error),
  )
}
