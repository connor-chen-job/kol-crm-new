export enum CollaborationStatus {
  IDENTIFIED = 'identified',
  CONTACTED = 'contacted',
  NEGOTIATING = 'negotiating',
  AGREED = 'agreed',
  CONTENT_REVIEW = 'content_review',
  PUBLISHED = 'published',
  PAID = 'paid',
  CANCELLED = 'cancelled',
}

export interface CollaborationLink {
  id: string
  collaboration_id: string
  platform: string
  url: string
  published_at: string | null
  created_at: string
  updated_at: string | null
}

export interface Collaboration {
  id: string
  campaign_id: string
  kol_id: string
  assigned_bd: string | null
  status: CollaborationStatus
  agreed_price: number | null
  contract_notes: string | null
  publish_deadline: string | null
  kol_name: string | null
  campaign_name: string | null
  links: CollaborationLink[]
  created_at: string
  updated_at: string | null
}

export interface CollaborationCreatePayload {
  campaign_id: string
  kol_id: string
  assigned_bd?: string
}

export interface CollaborationUpdatePayload {
  agreed_price?: number
  contract_notes?: string
  publish_deadline?: string
}

export interface CollaborationLinkPayload {
  platform: string
  url: string
  published_at?: string
}

export interface CollaborationListResponse {
  items: Collaboration[]
  total: number
  page: number
  page_size: number
}
