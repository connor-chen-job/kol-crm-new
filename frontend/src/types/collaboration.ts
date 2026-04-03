export enum CollaborationStatus {
  YET_ASSIGNED_BD = 'yet_assigned_bd',
  ASSIGNED_BD = 'assigned_bd',
  CONTACTED = 'contacted',
  RESPONDED = 'responded',
  CONFIRMED = 'confirmed',
  WHITELISTED = 'whitelisted',
  REJECTED = 'rejected',
}

export enum RebateType {
  MEME = 'meme',
  CARD = 'card',
  FUTURE = 'future',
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
  kol_region: string | null
  assigned_bd_name: string | null
  campaign_name: string | null
  links: CollaborationLink[]
  // Whitelist fields
  referral_code: string | null
  wallet_id: string | null
  rebate_type: string[] | null
  meme_rebate_rate: number | null
  futures_rebate_rate: number | null
  card_vip_type: string | null
  whitelisted_date: string | null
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

export interface WhitelistPayload {
  referral_code?: string
  wallet_id?: string
  rebate_type?: RebateType[]
  meme_rebate_rate?: number
  futures_rebate_rate?: number
  card_vip_type?: string
  whitelisted_date?: string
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
