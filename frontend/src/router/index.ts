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
        meta: { title: 'Dashboard' },
      },
      {
        path: 'kols',
        name: 'KOLList',
        component: () => import('@/views/kol/KOLList.vue'),
        meta: { title: 'KOL Pool' },
      },
      {
        path: 'kols/new',
        name: 'KOLCreate',
        component: () => import('@/views/kol/KOLForm.vue'),
        meta: { title: 'New KOL' },
      },
      {
        path: 'kols/:id',
        name: 'KOLDetail',
        component: () => import('@/views/kol/KOLDetail.vue'),
        meta: { title: 'KOL Detail' },
      },
      {
        path: 'kols/:id/edit',
        name: 'KOLEdit',
        component: () => import('@/views/kol/KOLForm.vue'),
        meta: { title: 'Edit KOL' },
      },
      {
        path: 'region-board',
        name: 'RegionBoard',
        component: () => import('@/views/admin/RegionBoard.vue'),
        meta: { title: 'Region Board', requiresManager: true },
      },
      {
        path: 'crawler',
        name: 'CrawlerDashboard',
        component: () => import('@/views/crawler/CrawlerDashboard.vue'),
        meta: { title: 'Crawler Management' },
      },
      {
        path: 'admin/users',
        name: 'UserManagement',
        component: () => import('@/views/admin/UserManagement.vue'),
        meta: { title: 'User Management', requiresAdmin: true },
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

  if (to.meta.requiresManager) {
    const userStr = localStorage.getItem('user')
    if (userStr) {
      const user = JSON.parse(userStr)
      if (user.role !== 'admin' && user.role !== 'regional_manager') {
        next({ path: '/dashboard' })
        return
      }
    }
  }

  next()
})

export default router
