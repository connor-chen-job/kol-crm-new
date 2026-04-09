import client from './client'
import type {
  KOL,
  KOLFilter,
  KOLCreatePayload,
  KOLUpdatePayload,
  KOLListResponse,
  PlatformCreatePayload,
  KOLPlatform,
} from '@/types/kol'

export function getKOLs(filters: KOLFilter = {}, page = 1, pageSize = 20) {
  return client.get<KOLListResponse>('/kols', {
    params: { ...filters, page, page_size: pageSize },
  })
}

export function getKOL(id: string) {
  return client.get<KOL>(`/kols/${id}`)
}

export function createKOL(payload: KOLCreatePayload) {
  return client.post<KOL>('/kols', payload)
}

export function updateKOL(id: string, payload: KOLUpdatePayload) {
  return client.patch<KOL>(`/kols/${id}`, payload)
}

export function deleteKOL(id: string) {
  return client.delete(`/kols/${id}`)
}

export function addPlatform(kolId: string, payload: PlatformCreatePayload) {
  return client.post<KOLPlatform>(`/kols/${kolId}/platforms`, payload)
}

export function exportKOLs(filters: KOLFilter = {}) {
  return client.get('/kols/export', {
    params: filters,
    responseType: 'blob',
  })
}

export function setKOLFollowUpStatus(kolId: string, status: string) {
  return client.post<{ status: string; collab_id: string }>(`/kols/${kolId}/follow-up-status`, { status })
}
