export enum CollaborationStatus {
  IDENTIFIED = 'identified',
  CONTACTED = 'contacted',
  NEGOTIATING = 'negotiating',
  AGREED = 'agreed',
  CONTENT_REVIEW = 'content_review',
  PUBLISHED = 'published',
  PAID = 'paid',
}

export interface Collaboration {
  id: number
  kol_id: number
  kol_name: string
  campaign_id: number
  campaign_name: string
  status: CollaborationStatus
  agreed_price: number | null
  currency: string
  content_type: string
  content_brief: string
  content_url: string | null
  publish_date: string | null
  payment_date: string | null
  notes: string
  links: CollaborationLink[]
  created_at: string
  updated_at: string
}

export interface CollaborationLink {
  id: number
  collaboration_id: number
  url: string
  short_url: string
  platform: string
  clicks: number
  conversions: number
  revenue: number
}

export interface CollaborationCreatePayload {
  kol_id: number
  campaign_id: number
  content_type: string
  content_brief: string
  agreed_price?: number
  currency?: string
  notes?: string
}

export interface CollaborationUpdatePayload {
  status?: CollaborationStatus
  agreed_price?: number
  currency?: string
  content_type?: string
  content_brief?: string
  content_url?: string
  publish_date?: string
  payment_date?: string
  notes?: string
}

export interface CollaborationLinkPayload {
  url: string
  platform: string
}

export interface CollaborationListResponse {
  items: Collaboration[]
  total: number
  page: number
  page_size: number
}
