export const mockUser = {
  id: 'u-001', email: 'admin@kol-crm.com', full_name: 'Demo Admin',
  role: 'admin', region_id: null, is_active: true,
  created_at: '2026-01-01T00:00:00Z', updated_at: '2026-01-01T00:00:00Z',
}

export const mockToken = {
  access_token: 'demo-access-token', refresh_token: 'demo-refresh-token', token_type: 'bearer',
}

export const mockKOLs = [
  { id: 'k-001', name: 'CryptoAlpha', contact_person: 'Alex Chen', region_id: 'US', tags: ['DeFi', 'Trading', 'Education'], contact_info: { telegram: '@cryptoalpha', email: 'alex@crypto.com' }, pricing: { tweet: 500, thread: 1200, video: 3000 }, notes: '头部 DeFi KOL，内容质量高', quality_score: 92, source: 'manual', created_at: '2026-01-15T10:00:00Z', updated_at: '2026-02-01T10:00:00Z', platforms: [
    { id: 'p-001', kol_id: 'k-001', platform: 'Twitter', handle: '@CryptoAlpha', url: null, followers: 285000, engagement_rate: 4.2, last_synced_at: '2026-03-18T00:00:00Z', created_at: '2026-01-15T10:00:00Z', updated_at: null },
    { id: 'p-002', kol_id: 'k-001', platform: 'YouTube', handle: 'CryptoAlpha', url: null, followers: 120000, engagement_rate: 5.1, last_synced_at: '2026-03-18T00:00:00Z', created_at: '2026-01-15T10:00:00Z', updated_at: null },
  ]},
  { id: 'k-002', name: 'DeFi Daily', contact_person: 'Sarah Wang', region_id: 'APAC', tags: ['DeFi', 'Yield', 'Analysis'], contact_info: { telegram: '@defidaily', wechat: 'defidaily_wx' }, pricing: { tweet: 300, thread: 800 }, notes: 'DeFi 深度分析', quality_score: 85, source: 'crawler', created_at: '2026-01-20T10:00:00Z', updated_at: '2026-02-10T10:00:00Z', platforms: [
    { id: 'p-003', kol_id: 'k-002', platform: 'Twitter', handle: '@DeFiDaily', url: null, followers: 156000, engagement_rate: 3.8, last_synced_at: '2026-03-17T00:00:00Z', created_at: '2026-01-20T10:00:00Z', updated_at: null },
    { id: 'p-004', kol_id: 'k-002', platform: '小红书', handle: 'DeFi每日分析', url: null, followers: 89000, engagement_rate: 6.2, last_synced_at: '2026-03-17T00:00:00Z', created_at: '2026-01-20T10:00:00Z', updated_at: null },
  ]},
  { id: 'k-003', name: 'NFT Insider', contact_person: 'Mike Liu', region_id: 'EU', tags: ['NFT', 'Art', 'Metaverse'], contact_info: { discord: 'nftinsider#1234' }, pricing: { tweet: 400, video: 2000 }, notes: 'NFT 领域意见领袖', quality_score: 78, source: 'referral', created_at: '2026-02-01T10:00:00Z', updated_at: '2026-02-20T10:00:00Z', platforms: [
    { id: 'p-005', kol_id: 'k-003', platform: 'Twitter', handle: '@NFTInsider', url: null, followers: 98000, engagement_rate: 5.5, last_synced_at: '2026-03-16T00:00:00Z', created_at: '2026-02-01T10:00:00Z', updated_at: null },
  ]},
  { id: 'k-004', name: 'Blockchain Brasil', contact_person: 'Carlos Souza', region_id: 'LATAM', tags: ['Blockchain', 'Education', 'LATAM'], contact_info: { telegram: '@blockbrasil' }, pricing: { tweet: 200, thread: 500 }, notes: '拉美区块链教育 KOL', quality_score: 71, source: 'crawler', created_at: '2026-02-10T10:00:00Z', updated_at: '2026-03-01T10:00:00Z', platforms: [
    { id: 'p-006', kol_id: 'k-004', platform: 'Twitter', handle: '@BlockBrasil', url: null, followers: 67000, engagement_rate: 4.0, last_synced_at: '2026-03-15T00:00:00Z', created_at: '2026-02-10T10:00:00Z', updated_at: null },
    { id: 'p-007', kol_id: 'k-004', platform: 'YouTube', handle: 'BlockchainBrasil', url: null, followers: 45000, engagement_rate: 3.5, last_synced_at: '2026-03-15T00:00:00Z', created_at: '2026-02-10T10:00:00Z', updated_at: null },
  ]},
  { id: 'k-005', name: 'Web3 MEA', contact_person: 'Ahmed Hassan', region_id: 'MEA', tags: ['Web3', 'Gaming', 'Infrastructure'], contact_info: { telegram: '@web3mea' }, pricing: { tweet: 250, video: 1500 }, notes: '中东非洲 Web3 推广', quality_score: 65, source: 'manual', created_at: '2026-02-15T10:00:00Z', updated_at: '2026-03-05T10:00:00Z', platforms: [
    { id: 'p-008', kol_id: 'k-005', platform: 'Twitter', handle: '@Web3MEA', url: null, followers: 43000, engagement_rate: 3.2, last_synced_at: '2026-03-14T00:00:00Z', created_at: '2026-02-15T10:00:00Z', updated_at: null },
  ]},
]

export const mockCampaigns = [
  { id: 'c-001', name: 'Q1 2026 DeFi Launch', description: 'DeFi 新产品发布推广活动', start_date: '2026-01-15', end_date: '2026-03-31', budget: 50000, status: 'active', collaboration_count: 8, created_at: '2026-01-10T10:00:00Z', updated_at: '2026-02-01T10:00:00Z' },
  { id: 'c-002', name: 'NFT Collection Drop', description: 'NFT 系列发行推广', start_date: '2026-02-01', end_date: '2026-04-30', budget: 30000, status: 'active', collaboration_count: 5, created_at: '2026-01-25T10:00:00Z', updated_at: '2026-02-15T10:00:00Z' },
  { id: 'c-003', name: 'GameFi Summer Event', description: 'GameFi 夏季推广活动', start_date: '2026-06-01', end_date: '2026-08-31', budget: 80000, status: 'draft', collaboration_count: 0, created_at: '2026-03-01T10:00:00Z', updated_at: null },
]

export const mockCollaborations = [
  { id: 'co-001', campaign_id: 'c-001', kol_id: 'k-001', assigned_bd: 'u-001', status: 'published', agreed_price: 3500, contract_notes: '3条推文+1个视频', publish_deadline: '2026-03-15', kol_name: 'CryptoAlpha', campaign_name: 'Q1 2026 DeFi Launch', links: [{ id: 'l-001', collaboration_id: 'co-001', platform: 'Twitter', url: 'https://twitter.com/example/1', published_at: '2026-03-10T10:00:00Z', created_at: '2026-03-10T10:00:00Z', updated_at: null }], created_at: '2026-01-20T10:00:00Z', updated_at: '2026-03-10T10:00:00Z' },
  { id: 'co-002', campaign_id: 'c-001', kol_id: 'k-002', assigned_bd: 'u-001', status: 'content_review', agreed_price: 2000, contract_notes: '2条推文', publish_deadline: '2026-03-20', kol_name: 'DeFi Daily', campaign_name: 'Q1 2026 DeFi Launch', links: [], created_at: '2026-01-22T10:00:00Z', updated_at: '2026-03-05T10:00:00Z' },
  { id: 'co-003', campaign_id: 'c-001', kol_id: 'k-003', assigned_bd: null, status: 'negotiating', agreed_price: null, contract_notes: null, publish_deadline: null, kol_name: 'NFT Insider', campaign_name: 'Q1 2026 DeFi Launch', links: [], created_at: '2026-02-01T10:00:00Z', updated_at: '2026-02-20T10:00:00Z' },
  { id: 'co-004', campaign_id: 'c-002', kol_id: 'k-003', assigned_bd: 'u-001', status: 'agreed', agreed_price: 2500, contract_notes: '1个视频+社区 AMA', publish_deadline: '2026-04-01', kol_name: 'NFT Insider', campaign_name: 'NFT Collection Drop', links: [], created_at: '2026-02-05T10:00:00Z', updated_at: '2026-03-01T10:00:00Z' },
  { id: 'co-005', campaign_id: 'c-001', kol_id: 'k-004', assigned_bd: null, status: 'contacted', agreed_price: null, contract_notes: null, publish_deadline: null, kol_name: 'Blockchain Brasil', campaign_name: 'Q1 2026 DeFi Launch', links: [], created_at: '2026-02-10T10:00:00Z', updated_at: '2026-02-15T10:00:00Z' },
  { id: 'co-006', campaign_id: 'c-001', kol_id: 'k-005', assigned_bd: null, status: 'identified', agreed_price: null, contract_notes: null, publish_deadline: null, kol_name: 'Web3 MEA', campaign_name: 'Q1 2026 DeFi Launch', links: [], created_at: '2026-02-15T10:00:00Z', updated_at: null },
  { id: 'co-007', campaign_id: 'c-002', kol_id: 'k-001', assigned_bd: 'u-001', status: 'paid', agreed_price: 5000, contract_notes: '全套推广包', publish_deadline: '2026-03-01', kol_name: 'CryptoAlpha', campaign_name: 'NFT Collection Drop', links: [{ id: 'l-002', collaboration_id: 'co-007', platform: 'YouTube', url: 'https://youtube.com/example/1', published_at: '2026-02-28T10:00:00Z', created_at: '2026-02-28T10:00:00Z', updated_at: null }], created_at: '2026-02-01T10:00:00Z', updated_at: '2026-03-05T10:00:00Z' },
]

export const mockCampaignReport = {
  total_clicks: 28500, total_conversions: 1420, total_revenue: 142000, roi: 2.84,
  daily_metrics: Array.from({ length: 30 }, (_, i) => ({
    date: `2026-02-${String(i + 1).padStart(2, '0')}`,
    clicks: Math.floor(Math.random() * 1500) + 500,
    conversions: Math.floor(Math.random() * 80) + 20,
    revenue: Math.floor(Math.random() * 8000) + 2000,
  })),
}

export const mockDashboardStats = { total_kols: 5, active_campaigns: 2, pending_collaborations: 3, crawl_jobs: 2 }

export const mockRecentActivities = [
  { id: 'a-001', type: 'collaboration', description: 'CryptoAlpha 发布了推广内容', time: '2026-03-18 14:30' },
  { id: 'a-002', type: 'kol', description: '新增 KOL: Web3 MEA', time: '2026-03-17 10:00' },
  { id: 'a-003', type: 'campaign', description: 'GameFi Summer Event 活动创建', time: '2026-03-16 16:45' },
  { id: 'a-004', type: 'crawler', description: 'Twitter 爬虫任务完成，发现 23 个新 KOL', time: '2026-03-15 09:00' },
  { id: 'a-005', type: 'collaboration', description: 'DeFi Daily 内容审核中', time: '2026-03-14 11:20' },
]

export const mockAffiliates = [
  { id: 'af-001', name: 'CryptoAlpha Affiliate', platform: 'Twitter', region: 'US', commission_rate: 0.08, total_clicks: 15200, total_conversions: 340, total_revenue: 68000, status: 'active', created_at: '2026-01-15' },
  { id: 'af-002', name: 'DeFi Daily Link', platform: '小红书', region: 'CN', commission_rate: 0.06, total_clicks: 8900, total_conversions: 210, total_revenue: 42000, status: 'active', created_at: '2026-01-20' },
  { id: 'af-003', name: 'NFT Promo EU', platform: 'YouTube', region: 'EU', commission_rate: 0.10, total_clicks: 5600, total_conversions: 95, total_revenue: 19000, status: 'inactive', created_at: '2026-02-01' },
]

export const mockCrawlerJobs = [
  { id: 'cj-001', platform: 'twitter', status: 'completed', params: { keyword: 'DeFi KOL', max_results: 50 }, results_count: 23, error_message: null, started_at: '2026-03-15T08:00:00Z', completed_at: '2026-03-15T08:45:00Z', created_at: '2026-03-15T07:55:00Z' },
  { id: 'cj-002', platform: 'youtube', status: 'running', params: { keyword: 'crypto education', max_results: 30 }, results_count: 0, error_message: null, started_at: '2026-03-18T10:00:00Z', completed_at: null, created_at: '2026-03-18T09:55:00Z' },
]

export const mockUsers = [
  { id: 'u-001', email: 'admin@kol-crm.com', full_name: 'Demo Admin', role: 'admin', is_active: true, created_at: '2026-01-01T00:00:00Z' },
  { id: 'u-002', email: 'manager@kol-crm.com', full_name: '张经理', role: 'regional_manager', is_active: true, created_at: '2026-01-05T00:00:00Z' },
  { id: 'u-003', email: 'bd1@kol-crm.com', full_name: '李明', role: 'bd_fulltime', is_active: true, created_at: '2026-01-10T00:00:00Z' },
  { id: 'u-004', email: 'bd2@kol-crm.com', full_name: '王芳', role: 'bd_parttime', is_active: false, created_at: '2026-02-01T00:00:00Z' },
]
