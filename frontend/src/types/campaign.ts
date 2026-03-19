export interface CampaignLink {
  id: number
  campaign_id: number
  collaboration_id: number
  url: string
  short_url: string
  platform: string
  clicks: number
  conversions: number
  revenue: number
  created_at: string
  updated_at: string
}

export interface LinkMetrics {
  link_id: number
  url: string
  platform: string
  clicks: number
  conversions: number
  revenue: number
  conversion_rate: number
  cost_per_click: number
}

export interface Campaign {
  id: number
  name: string
  description: string
  status: string
  start_date: string
  end_date: string
  budget: number
  spent: number
  target_regions: string[]
  target_tags: string[]
  collaboration_count: number
  total_clicks: number
  total_conversions: number
  total_revenue: number
  created_by: number
  created_at: string
  updated_at: string
  links: CampaignLink[]
}

export interface CampaignCreatePayload {
  name: string
  description: string
  start_date: string
  end_date: string
  budget: number
  target_regions: string[]
  target_tags: string[]
}

export interface CampaignUpdatePayload extends Partial<CampaignCreatePayload> {
  status?: string
}

export interface CampaignReport {
  campaign: Campaign
  links: LinkMetrics[]
  total_clicks: number
  total_conversions: number
  total_revenue: number
  roi: number
  daily_metrics: {
    date: string
    clicks: number
    conversions: number
    revenue: number
  }[]
}

export interface CampaignListResponse {
  items: Campaign[]
  total: number
  page: number
  page_size: number
}
