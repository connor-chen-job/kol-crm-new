import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'

const routes: RouteRecordRaw[] = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { public: true },
  },
  {
    path: '/',
    component: () => import('@/components/layout/AppLayout.vue'),
    children: [
      {
        path: '',
        redirect: '/dashboard',
      },
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/Dashboard.vue'),
        meta: { title: '仪表盘' },
      },
      {
        path: 'kols',
        name: 'KOLList',
        component: () => import('@/views/kol/KOLList.vue'),
        meta: { title: 'KOL池' },
      },
      {
        path: 'kols/new',
        name: 'KOLCreate',
        component: () => import('@/views/kol/KOLForm.vue'),
        meta: { title: '新建KOL' },
      },
      {
        path: 'kols/:id',
        name: 'KOLDetail',
        component: () => import('@/views/kol/KOLDetail.vue'),
        meta: { title: 'KOL详情' },
      },
      {
        path: 'kols/:id/edit',
        name: 'KOLEdit',
        component: () => import('@/views/kol/KOLForm.vue'),
        meta: { title: '编辑KOL' },
      },
      {
        path: 'campaigns',
        name: 'CampaignList',
        component: () => import('@/views/campaign/CampaignList.vue'),
        meta: { title: '活动列表' },
      },
      {
        path: 'campaigns/:id',
        name: 'CampaignDetail',
        component: () => import('@/views/campaign/CampaignDetail.vue'),
        meta: { title: '活动详情' },
      },
      {
        path: 'campaigns/:id/report',
        name: 'CampaignReport',
        component: () => import('@/views/campaign/CampaignReport.vue'),
        meta: { title: '活动报告' },
      },
      {
        path: 'collaborations',
        name: 'CollaborationBoard',
        component: () => import('@/views/collaboration/CollaborationBoard.vue'),
        meta: { title: '合作看板' },
      },
      {
        path: 'collaborations/:id',
        name: 'CollaborationForm',
        component: () => import('@/views/collaboration/CollaborationForm.vue'),
        meta: { title: '合作详情' },
      },
      {
        path: 'affiliates',
        name: 'AffiliateList',
        component: () => import('@/views/affiliate/AffiliateList.vue'),
        meta: { title: 'Affiliate' },
      },
      {
        path: 'crawler',
        name: 'CrawlerDashboard',
        component: () => import('@/views/crawler/CrawlerDashboard.vue'),
        meta: { title: '爬虫管理' },
      },
      {
        path: 'admin/users',
        name: 'UserManagement',
        component: () => import('@/views/admin/UserManagement.vue'),
        meta: { title: '用户管理', requiresAdmin: true },
      },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
})

router.beforeEach((to, _from, next) => {
  const token = localStorage.getItem('access_token')

  if (to.meta.public) {
    if (token && to.name === 'Login') {
      next({ path: '/dashboard' })
    } else {
      next()
    }
    return
  }

  if (!token) {
    next({ path: '/login', query: { redirect: to.fullPath } })
    return
  }

  if (to.meta.requiresAdmin) {
    const userStr = localStorage.getItem('user')
    if (userStr) {
      const user = JSON.parse(userStr)
      if (user.role !== 'admin') {
        next({ path: '/dashboard' })
        return
      }
    }
  }

  next()
})

export default router
