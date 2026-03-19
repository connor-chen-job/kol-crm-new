import client from './client'
import type {
  Collaboration,
  CollaborationCreatePayload,
  CollaborationUpdatePayload,
  CollaborationLinkPayload,
  CollaborationLink,
  CollaborationListResponse,
} from '@/types/collaboration'

export function getCollaborations(page = 1, pageSize = 20, status?: string, campaignId?: number) {
  return client.get<CollaborationListResponse>('/collaborations', {
    params: { page, page_size: pageSize, status, campaign_id: campaignId },
  })
}

export function getCollaboration(id: number) {
  return client.get<Collaboration>(`/collaborations/${id}`)
}

export function createCollaboration(payload: CollaborationCreatePayload) {
  return client.post<Collaboration>('/collaborations', payload)
}

export function updateCollaboration(id: number, payload: CollaborationUpdatePayload) {
  return client.put<Collaboration>(`/collaborations/${id}`, payload)
}

export function deleteCollaboration(id: number) {
  return client.delete(`/collaborations/${id}`)
}

export function updateCollaborationStatus(id: number, status: string) {
  return client.patch<Collaboration>(`/collaborations/${id}/status`, { status })
}

export function addCollaborationLink(id: number, payload: CollaborationLinkPayload) {
  return client.post<CollaborationLink>(`/collaborations/${id}/links`, payload)
}

export function getCollaborationLinks(id: number) {
  return client.get<CollaborationLink[]>(`/collaborations/${id}/links`)
}
