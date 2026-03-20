export interface Campaign {
  id: string
  name: string
  description: string | null
  start_date: string
  end_date: string
  budget: number
  status: string
  collaboration_count: number
  created_at: string
  updated_at: string | null
}

export interface CampaignCreatePayload {
  name: string
  description?: string
  start_date: string
  end_date: string
  budget: number
}

export type CampaignUpdatePayload = Partial<CampaignCreatePayload>

export interface CampaignReport {
  campaign: Campaign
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
