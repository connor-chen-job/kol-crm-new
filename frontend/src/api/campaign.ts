import client from './client'
import type {
  Campaign,
  CampaignCreatePayload,
  CampaignUpdatePayload,
  CampaignListResponse,
  CampaignReport,
} from '@/types/campaign'

export function getCampaigns(page = 1, pageSize = 20, status?: string) {
  return client.get<CampaignListResponse>('/campaigns', {
    params: { page, page_size: pageSize, status },
  })
}

export function getCampaign(id: string) {
  return client.get<Campaign>(`/campaigns/${id}`)
}

export function createCampaign(payload: CampaignCreatePayload) {
  return client.post<Campaign>('/campaigns', payload)
}

export function updateCampaign(id: string, payload: CampaignUpdatePayload) {
  return client.patch<Campaign>(`/campaigns/${id}`, payload)
}

export function deleteCampaign(id: string) {
  return client.delete(`/campaigns/${id}`)
}

export function getCampaignReport(id: string) {
  return client.get<CampaignReport>(`/campaigns/${id}/report`)
}
