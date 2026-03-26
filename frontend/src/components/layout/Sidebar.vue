<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useI18n } from '@/i18n'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const { t } = useI18n()

const activeMenu = computed(() => {
  const path = route.path
  if (path.startsWith('/kols')) return '/kols'
  if (path.startsWith('/crawler')) return '/crawler'
  if (path.startsWith('/admin')) return '/admin/users'
  return path
})

const navItems = computed(() => {
  const items = [
    { path: '/dashboard', labelKey: 'nav.dashboard', icon: 'dashboard' },
    { path: '/kols', labelKey: 'nav.kols', icon: 'group' },
  ]
  if (authStore.isAdmin) {
    items.push({ path: '/crawler', labelKey: 'nav.crawler', icon: 'bug_report' })
    items.push({ path: '/admin/users', labelKey: 'nav.admin', icon: 'settings' })
  }
  return items
})

function navigate(path: string) {
  router.push(path)
}
</script>

<template>
  <aside class="fixed left-0 top-0 bottom-0 w-64 bg-slate-50 z-40 hidden md:flex flex-col font-body">
    <div class="flex items-center gap-3 px-6 py-6">
      <div class="w-10 h-10 rounded-xl bg-primary flex items-center justify-center">
        <span class="material-symbols-outlined text-white text-xl">hub</span>
      </div>
      <div>
        <div class="font-headline text-lg font-extrabold text-primary tracking-tight">KOL CRM</div>
        <div class="text-xs text-on-surface-variant -mt-0.5">{{ t('login.subtitle') }}</div>
      </div>
    </div>

    <nav class="flex-1 mt-4 px-3 space-y-1">
      <button
        v-for="item in navItems"
        :key="item.path"
        :class="[
          'w-full flex items-center gap-3 px-4 py-3 text-sm transition-all duration-150 cursor-pointer',
          activeMenu === item.path
            ? 'border-l-4 border-primary bg-indigo-50 text-primary font-semibold rounded-r-full'
            : 'border-l-4 border-transparent text-on-surface-variant hover:bg-slate-100 rounded-r-full',
        ]"
        @click="navigate(item.path)"
      >
        <span class="material-symbols-outlined text-xl">{{ item.icon }}</span>
        <span>{{ t(item.labelKey) }}</span>
      </button>
    </nav>

    <div class="px-6 py-5 text-xs text-outline">v1.0</div>
  </aside>
</template>
