export interface KOLPlatform {
  id: string
  kol_id: string
  platform: string
  handle: string
  url: string | null
  followers: number | null
  engagement_rate: number | null
  last_post_time: string | null
  avg_views_7d: number | null
  avg_likes_7d: number | null
  avg_retweets_7d: number | null
  last_scraped_at: string | null
  created_at: string
  updated_at: string | null
}

export interface KOL {
  id: string
  name: string
  contact_person: string
  region_id: string | null
  tags: string[]
  contact_info: Record<string, string>
  pricing: Record<string, number | string>
  notes: string
  quality_score: number | null
  source: string
  latest_collab_status: string | null
  created_at: string
  updated_at: string
  platforms: KOLPlatform[]
  assigned_bd_name?: string
}

export interface KOLFilter {
  keyword?: string
  region_id?: string
  tags?: string[]
  min_followers?: number
  max_followers?: number
  min_engagement?: number
  max_engagement?: number
  min_score?: number
  max_score?: number
  source?: string
  collab_status?: string
  assigned_bd?: string
  platform?: string
}

export interface KOLCreatePayload {
  name: string
  contact_person: string
  contact_info: Record<string, string>
  region_id?: string
  tags: string[]
  pricing: Record<string, number | string>
  notes?: string
}

export type KOLUpdatePayload = Partial<KOLCreatePayload>

export interface PlatformCreatePayload {
  platform: string
  handle: string
  url?: string
}

export interface KOLListResponse {
  items: KOL[]
  total: number
  page: number
  page_size: number
}
