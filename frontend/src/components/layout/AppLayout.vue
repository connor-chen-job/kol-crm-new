<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useI18n } from '@/i18n'
import Sidebar from './Sidebar.vue'
import HeaderBar from './Header.vue'
import OnboardingGuide from '../OnboardingGuide.vue'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const { t } = useI18n()

// Key changes when user switches role, forcing full re-render of child views
const layoutKey = computed(() => `${authStore.user?.id}-${authStore.user?.role}`)

const activeMenu = computed(() => {
  const path = route.path
  if (path.startsWith('/kols')) return '/kols'
  return path
})

const mobileNavItems = computed(() => {
  const items = [
    { path: '/dashboard', labelKey: 'nav.dashboard', icon: 'dashboard' },
    { path: '/kols', labelKey: 'nav.kols', icon: 'group' },
    { path: '/dashboard', labelKey: 'header.profile', icon: 'person' },
  ]
  return items
})

function navigate(path: string) {
  router.push(path)
}
</script>

<template>
  <div class="min-h-screen bg-surface">
    <Sidebar :key="layoutKey" />
    <div class="md:ml-64 flex flex-col min-h-screen">
      <HeaderBar />
      <main class="flex-1 p-4 md:px-10 md:pt-8 md:pb-8 overflow-y-auto pb-20">
        <RouterView :key="layoutKey" />
      </main>
    </div>

    <!-- Onboarding Guide (first login) -->
    <OnboardingGuide />

    <!-- Mobile Bottom Navigation -->
    <nav
      class="fixed bottom-0 left-0 right-0 z-50 bg-white/95 backdrop-blur-xl border-t border-outline-variant/20 md:hidden"
    >
      <div class="flex items-center justify-around h-16">
        <button
          v-for="item in mobileNavItems"
          :key="item.labelKey"
          :class="[
            'flex flex-col items-center justify-center gap-0.5 min-w-[64px] min-h-[44px] px-3 py-1 transition cursor-pointer',
            activeMenu === item.path ? 'text-primary' : 'text-on-surface-variant',
          ]"
          @click="navigate(item.path)"
        >
          <span class="material-symbols-outlined text-xl">{{ item.icon }}</span>
          <span class="text-[10px] font-medium">{{ t(item.labelKey) }}</span>
        </button>
      </div>
    </nav>
  </div>
</template>
