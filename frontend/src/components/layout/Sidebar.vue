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
  <aside
    class="fixed left-0 top-0 bottom-0 w-64 bg-stone-50 z-40 hidden md:flex flex-col font-body border-r border-outline-variant/20"
  >
    <div class="flex items-center gap-3 px-6 py-6">
      <div
        class="w-10 h-10 rounded-xl bg-gradient-to-br from-primary to-primary-container flex items-center justify-center"
      >
        <span class="material-symbols-outlined text-white text-xl">local_cafe</span>
      </div>
      <div>
        <div class="font-headline text-lg font-extrabold text-primary tracking-tight">{{ t('sidebar.bgw_cafe') }}</div>
        <div class="text-[10px] text-on-surface-variant uppercase tracking-widest font-bold -mt-0.5">
          {{ t('sidebar.admin_workspace') }}
        </div>
      </div>
    </div>

    <nav class="flex-1 mt-4 px-3 space-y-1">
      <button
        v-for="item in navItems"
        :key="item.path"
        :class="[
          'w-full flex items-center gap-3 px-4 py-3 text-sm transition-all duration-150 cursor-pointer rounded-lg',
          activeMenu === item.path
            ? 'bg-white text-amber-700 font-semibold shadow-sm'
            : 'text-stone-600 hover:bg-stone-200/50',
        ]"
        @click="navigate(item.path)"
      >
        <span class="material-symbols-outlined text-xl">{{ item.icon }}</span>
        <span>{{ t(item.labelKey) }}</span>
      </button>
    </nav>

    <div class="px-4 py-4">
      <button
        class="w-full py-3 rounded-xl bg-gradient-to-r from-primary to-primary-container text-white font-semibold text-sm shadow-lg shadow-primary/20 hover:shadow-xl hover:shadow-primary/30 transition cursor-pointer flex items-center justify-center gap-2"
        @click="navigate('/collaborations/new')"
      >
        <span class="material-symbols-outlined text-lg">add</span>
        {{ t('sidebar.new_campaign') }}
      </button>
    </div>
    <div class="px-6 py-4 text-xs text-outline">v1.0</div>
  </aside>
</template>
