export interface KOLPlatform {
  id: number
  kol_id: number
  platform: string
  platform_id: string
  username: string
  url: string
  followers: number
  engagement_rate: number
  avg_views: number
  content_tags: string[]
  last_synced_at: string | null
  created_at: string
}

export interface KOL {
  id: number
  name: string
  region: string
  language: string
  tags: string[]
  contact_info: Record<string, string>
  pricing: Record<string, number | string>
  notes: string
  quality_score: number | null
  source: string
  total_followers: number
  avg_engagement_rate: number
  is_active: boolean
  created_at: string
  updated_at: string
  platforms: KOLPlatform[]
}

export interface KOLFilter {
  keyword?: string
  region?: string
  tags?: string[]
  followers_min?: number
  followers_max?: number
  engagement_min?: number
  engagement_max?: number
  score_min?: number
  score_max?: number
  source?: string
  is_active?: boolean
}

export interface KOLCreatePayload {
  name: string
  region: string
  language: string
  tags: string[]
  contact_info: Record<string, string>
  pricing: Record<string, number | string>
  notes: string
  source: string
}

export interface KOLUpdatePayload extends Partial<KOLCreatePayload> {}

export interface PlatformCreatePayload {
  platform: string
  platform_id: string
  username: string
  url: string
}

export interface KOLListResponse {
  items: KOL[]
  total: number
  page: number
  page_size: number
}
