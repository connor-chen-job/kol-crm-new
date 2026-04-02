import { ref, computed } from 'vue'

export type Locale = 'zh' | 'en'

const currentLocale = ref<Locale>((localStorage.getItem('locale') as Locale) || 'zh')

const messages: Record<Locale, Record<string, string>> = {
  zh: {
    // Sidebar
    'nav.dashboard': 'Dashboard',
    'nav.kols': 'KOL Pool',
    'nav.crawler': 'Crawler',
    'nav.admin': 'Admin',

    // Header
    'header.search': 'Search KOLs, tags...',
    'header.logout': 'Sign Out',
    'header.profile': 'Profile',

    // Roles
    'role.admin': 'Admin',
    'role.regional_manager': 'Regional Manager',
    'role.bd_fulltime': 'BD Full-time',
    'role.bd_parttime': 'BD Part-time',

    // Dashboard
    'dash.greeting': 'Hey, {name}',
    'dash.subtitle': "Here's your dashboard overview. Have a great day.",
    'dash.my_kols': 'My KOLs',
    'dash.pending': 'To Contact',
    'dash.in_progress': 'In Progress',
    'dash.completed': 'Completed',
    'dash.total_kols': 'Total KOLs',
    'dash.crawl_jobs': 'Crawl Jobs',
    'dash.my_followups': 'My Follow-ups',
    'dash.view_all_kols': 'View All KOLs',
    'dash.no_followups': 'No follow-ups yet',

    // KOL List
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

    // Filters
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

    // KOL Detail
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

    // Status
    'status.yet_assigned_bd': 'Yet assigned BD',
    'status.assigned_bd': 'Assigned BD, but yet contacted',
    'status.contacted': 'Contacted, but yet response',
    'status.responded': 'Responsed, negotiating',
    'status.confirmed': 'Confirmed, but yet whitelisted',
    'status.whitelisted': 'Confirmed, whitelisted',
    'status.rejected': 'Rejected',

    // Login
    'login.title': 'BGW Cafe Bar',
    'login.subtitle': 'Influencer Management',
    'login.select_role': 'Select a role to explore:',
    'login.form_title': 'Sign in to your account',
    'login.email': 'Email',
    'login.password': 'Password',
    'login.btn': 'Sign In',
    'login.logging_in': 'Signing in...',
    'login.success': 'Welcome back!',

    // Regions
    'region.US': 'US',
    'region.CN': 'China',
    'region.APAC': 'APAC',
    'region.JP': 'Japan',
    'region.KR': 'Korea',
    'region.EU': 'Europe',
    'region.LATAM': 'LATAM',
    'region.MEA': 'MEA',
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
    'dash.subtitle': "Here's your dashboard overview. Have a great day.",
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

    'status.yet_assigned_bd': 'Yet assigned BD',
    'status.assigned_bd': 'Assigned BD, but yet contacted',
    'status.contacted': 'Contacted, but yet response',
    'status.responded': 'Responsed, negotiating',
    'status.confirmed': 'Confirmed, but yet whitelisted',
    'status.whitelisted': 'Confirmed, whitelisted',
    'status.rejected': 'Rejected',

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
