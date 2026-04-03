import client from './client'
import type {
  Collaboration,
  CollaborationCreatePayload,
  CollaborationUpdatePayload,
  CollaborationLinkPayload,
  CollaborationLink,
  CollaborationListResponse,
  WhitelistPayload,
} from '@/types/collaboration'

export function getCollaborations(page = 1, pageSize = 20, status?: string, campaignId?: string, kolId?: string) {
  return client.get<CollaborationListResponse>('/collaborations', {
    params: { page, page_size: pageSize, status, campaign_id: campaignId, kol_id: kolId },
  })
}

export function getCollaboration(id: string) {
  return client.get<Collaboration>(`/collaborations/${id}`)
}

export function createCollaboration(payload: CollaborationCreatePayload) {
  return client.post<Collaboration>('/collaborations', payload)
}

export function updateCollaboration(id: string, payload: CollaborationUpdatePayload) {
  return client.patch<Collaboration>(`/collaborations/${id}`, payload)
}

export function updateCollaborationStatus(id: string, status: string) {
  return client.patch<Collaboration>(`/collaborations/${id}/status`, { status })
}

export function whitelistCollaboration(id: string, payload: WhitelistPayload) {
  return client.post<Collaboration>(`/collaborations/${id}/whitelist`, payload)
}

export function addCollaborationLink(id: string, payload: CollaborationLinkPayload) {
  return client.post<CollaborationLink>(`/collaborations/${id}/links`, payload)
}

export function getCollaborationLinks(id: string) {
  return client.get<CollaborationLink[]>(`/collaborations/${id}/links`)
}
