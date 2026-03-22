import { ref, computed } from 'vue'

export type Locale = 'zh' | 'en'

const currentLocale = ref<Locale>((localStorage.getItem('locale') as Locale) || 'zh')

const messages: Record<Locale, Record<string, string>> = {
  zh: {
    // Sidebar
    'nav.dashboard': '仪表盘',
    'nav.kols': 'KOL池',
    'nav.crawler': '爬虫',
    'nav.admin': '管理',

    // Header
    'header.search': '搜索 KOL、标签...',
    'header.logout': '退出登录',
    'header.profile': '个人中心',

    // Roles
    'role.admin': '管理员',
    'role.regional_manager': '区域经理',
    'role.bd_fulltime': 'BD 全职',
    'role.bd_parttime': 'BD 兼职',

    // Dashboard
    'dash.greeting': '你好，{name}',
    'dash.subtitle': '这是你的仪表盘概览，祝今天工作顺利。',
    'dash.my_kols': '我的KOL',
    'dash.pending': '待联系',
    'dash.in_progress': '跟进中',
    'dash.completed': '已完成',
    'dash.total_kols': 'KOL总数',
    'dash.crawl_jobs': '爬虫任务',
    'dash.my_followups': '我的跟进',
    'dash.view_all_kols': '查看全部 KOL',
    'dash.no_followups': '暂无跟进记录',

    // KOL List
    'kols.title': 'KOL池',
    'kols.subtitle': '管理和浏览你的 KOL 资源库',
    'kols.export': '导出 CSV',
    'kols.add': '新建 KOL',
    'kols.total': '共 {n} 个 KOL',
    'kols.col_kol': 'KOL',
    'kols.col_platform': '平台',
    'kols.col_followers': '粉丝数',
    'kols.col_7d': '7d 数据',
    'kols.col_last_post': '最近发帖',
    'kols.col_tags': '标签',
    'kols.col_actions': '操作',
    'kols.empty': '未找到符合条件的 KOL',
    'kols.filtering': '正在筛选：',
    'kols.clear_filter': '清除筛选',
    'kols.map_title': 'Global Reach Map',
    'kols.map_subtitle': 'KOL 地域分布概览',

    // Filters
    'filter.search': '搜索 KOL 名称、Handle...',
    'filter.all_regions': '全部区域',
    'filter.all_platforms': '全部平台',
    'filter.btn_filter': '筛选',
    'filter.btn_search': '搜索',
    'filter.tags': '标签',
    'filter.followers': '粉丝数',
    'filter.no_limit': '不限',
    'filter.collab_status': '合作状态',
    'filter.all': '全部',
    'filter.collaborated': '已合作',
    'filter.not_collaborated': '未合作',
    'filter.clear_all': '清除所有筛选',

    // KOL Detail
    'detail.back': '返回列表',
    'detail.edit': '编辑',
    'detail.tab_overview': '概览',
    'detail.tab_audience': '受众',
    'detail.tab_content': '内容',
    'detail.tab_campaigns': '活动记录',
    'detail.tab_followup': '跟进',
    'detail.tab_notes': '备注',
    'detail.contact_info': '联系信息',
    'detail.pricing': '报价信息',
    'detail.no_contact': '暂无联系信息',
    'detail.no_pricing': '暂无报价信息',
    'detail.audience_region': '受众地域分布',
    'detail.audience_lang': '语言分布',
    'detail.recent_content': '近期内容',
    'detail.campaign_add': '录入合作内容',
    'detail.campaign_name': '活动名称',
    'detail.campaign_url': '推文链接',
    'detail.campaign_records': '活动记录',
    'detail.campaign_empty': '暂无活动记录',
    'detail.followup_update': '更新跟进状态',
    'detail.followup_note': '添加备注...',
    'detail.followup_submit': '提交',
    'detail.followup_history': '跟进记录',
    'detail.followup_empty': '暂无跟进记录',
    'detail.notes_title': '内部备注',
    'detail.notes_empty': '暂无备注，点击编辑添加。',
    'detail.basic_info': '基本信息',

    // Status
    'status.pending': '待联系',
    'status.contacted': '已联系',
    'status.negotiating': '沟通中',
    'status.agreed': '已合作',
    'status.content_review': '内容审核',
    'status.published': '已发布',
    'status.paid': '已结算',
    'status.on_hold': '暂搁置',

    // Login
    'login.title': 'KOL CRM',
    'login.subtitle': '达人管理系统',
    'login.select_role': '选择角色登录，体验不同权限：',
    'login.form_title': '登录你的账号',
    'login.email': '邮箱',
    'login.password': '密码',
    'login.btn': '登录',
    'login.logging_in': '登录中...',
    'login.success': '登录成功',

    // Regions
    'region.US': '美国',
    'region.CN': '中国',
    'region.APAC': '亚太',
    'region.JP': '日本',
    'region.KR': '韩国',
    'region.EU': '欧洲',
    'region.LATAM': '拉美',
    'region.MEA': '中东非洲',
  },

  en: {
    'nav.dashboard': 'Dashboard',
    'nav.kols': 'KOL Pool',
    'nav.crawler': 'Crawler',
    'nav.admin': 'Admin',

    'header.search': 'Search KOLs, tags...',
    'header.logout': 'Sign Out',
    'header.profile': 'Profile',

    'role.admin': 'Admin',
    'role.regional_manager': 'Regional Manager',
    'role.bd_fulltime': 'BD Full-time',
    'role.bd_parttime': 'BD Part-time',

    'dash.greeting': 'Hey, {name}',
    'dash.subtitle': 'Here\'s your dashboard overview. Have a great day.',
    'dash.my_kols': 'My KOLs',
    'dash.pending': 'To Contact',
    'dash.in_progress': 'In Progress',
    'dash.completed': 'Completed',
    'dash.total_kols': 'Total KOLs',
    'dash.crawl_jobs': 'Crawl Jobs',
    'dash.my_followups': 'My Follow-ups',
    'dash.view_all_kols': 'View All KOLs',
    'dash.no_followups': 'No follow-ups yet',

    'kols.title': 'KOL Pool',
    'kols.subtitle': 'Discover and manage your KOL network',
    'kols.export': 'Export CSV',
    'kols.add': 'Add New KOL',
    'kols.total': '{n} KOLs',
    'kols.col_kol': 'KOL',
    'kols.col_platform': 'Platform',
    'kols.col_followers': 'Followers',
    'kols.col_7d': '7d Metrics',
    'kols.col_last_post': 'Last Post',
    'kols.col_tags': 'Tags',
    'kols.col_actions': 'Actions',
    'kols.empty': 'No KOLs found',
    'kols.filtering': 'Filtering: ',
    'kols.clear_filter': 'Clear',
    'kols.map_title': 'Global Reach Map',
    'kols.map_subtitle': 'KOL geographic distribution',

    'filter.search': 'Search by name, handle...',
    'filter.all_regions': 'All Regions',
    'filter.all_platforms': 'All Platforms',
    'filter.btn_filter': 'Filters',
    'filter.btn_search': 'Search',
    'filter.tags': 'Tags',
    'filter.followers': 'Followers',
    'filter.no_limit': 'Any',
    'filter.collab_status': 'Collab Status',
    'filter.all': 'All',
    'filter.collaborated': 'Collaborated',
    'filter.not_collaborated': 'Not Yet',
    'filter.clear_all': 'Clear all filters',

    'detail.back': 'Back to list',
    'detail.edit': 'Edit',
    'detail.tab_overview': 'Overview',
    'detail.tab_audience': 'Audience',
    'detail.tab_content': 'Content',
    'detail.tab_campaigns': 'Campaigns',
    'detail.tab_followup': 'Follow-up',
    'detail.tab_notes': 'Notes',
    'detail.contact_info': 'Contact Info',
    'detail.pricing': 'Pricing',
    'detail.no_contact': 'No contact info',
    'detail.no_pricing': 'No pricing info',
    'detail.audience_region': 'Audience by Region',
    'detail.audience_lang': 'Language Distribution',
    'detail.recent_content': 'Recent Content',
    'detail.campaign_add': 'Add Campaign Post',
    'detail.campaign_name': 'Campaign name',
    'detail.campaign_url': 'Post URL (https://x.com/...)',
    'detail.campaign_records': 'Campaign Records',
    'detail.campaign_empty': 'No campaign records yet',
    'detail.followup_update': 'Update Follow-up Status',
    'detail.followup_note': 'Add a note...',
    'detail.followup_submit': 'Submit',
    'detail.followup_history': 'Follow-up History',
    'detail.followup_empty': 'No follow-up records',
    'detail.notes_title': 'Internal Notes',
    'detail.notes_empty': 'No notes. Click edit to add.',
    'detail.basic_info': 'Basic Info',

    'status.pending': 'To Contact',
    'status.contacted': 'Contacted',
    'status.negotiating': 'Negotiating',
    'status.agreed': 'Agreed',
    'status.content_review': 'In Review',
    'status.published': 'Published',
    'status.paid': 'Settled',
    'status.on_hold': 'On Hold',

    'login.title': 'KOL CRM',
    'login.subtitle': 'Influencer Management',
    'login.select_role': 'Select a role to explore:',
    'login.form_title': 'Sign in to your account',
    'login.email': 'Email',
    'login.password': 'Password',
    'login.btn': 'Sign In',
    'login.logging_in': 'Signing in...',
    'login.success': 'Welcome back!',

    'region.US': 'US',
    'region.CN': 'China',
    'region.APAC': 'APAC',
    'region.JP': 'Japan',
    'region.KR': 'Korea',
    'region.EU': 'Europe',
    'region.LATAM': 'LATAM',
    'region.MEA': 'MEA',
  },
}

export function useI18n() {
  const locale = computed(() => currentLocale.value)

  function t(key: string, params?: Record<string, string | number>): string {
    let msg = messages[currentLocale.value]?.[key] || messages.zh[key] || key
    if (params) {
      for (const [k, v] of Object.entries(params)) {
        msg = msg.replace(`{${k}}`, String(v))
      }
    }
    return msg
  }

  function setLocale(l: Locale) {
    currentLocale.value = l
    localStorage.setItem('locale', l)
  }

  function toggleLocale() {
    setLocale(currentLocale.value === 'zh' ? 'en' : 'zh')
  }

  return { locale, t, setLocale, toggleLocale }
}
