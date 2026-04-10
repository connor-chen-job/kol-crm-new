<script setup lang="ts">
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useI18n } from '@/i18n'
import { mockUsersByEmail } from '@/mock/data'

const router = useRouter()
const authStore = useAuthStore()
const { t, locale, toggleLocale } = useI18n()

const isDemo = import.meta.env.VITE_DEMO === 'true'

const demoRoles = [
  { email: 'admin@kol-crm.com', label: 'Admin', role: 'admin' },
  { email: 'manager@kol-crm.com', label: 'Manager', role: 'regional_manager' },
  { email: 'bd@kol-crm.com', label: 'PayFi', role: 'payfi_bd' },
  { email: 'part@kol-crm.com', label: 'Trading', role: 'trading_bd' },
]

function switchRole(email: string) {
  const user = mockUsersByEmail[email]
  if (user) {
    authStore.user = { ...user }
    localStorage.setItem('user', JSON.stringify(user))
    // AppLayout uses a key based on user.id+role, so changing user triggers re-render
    // Also re-fetch dashboard data
    router.push('/dashboard')
  }
}

function handleCommand(command: string) {
  if (command === 'logout') {
    authStore.logout()
  } else if (command === 'profile') {
    router.push('/dashboard')
  }
}
</script>

<template>
  <header class="sticky top-0 z-30 bg-white/80 backdrop-blur-md shadow-[0_1px_3px_rgba(0,0,0,0.06)] font-body">
    <div class="flex items-center justify-between h-16 px-4 md:px-8">
      <!-- Left: Search (hidden on mobile) -->
      <div class="relative hidden md:block">
        <span class="material-symbols-outlined absolute left-3.5 top-1/2 -translate-y-1/2 text-outline text-lg"
          >search</span
        >
        <input
          type="text"
          :placeholder="t('header.search')"
          class="pl-10 pr-4 py-2.5 w-72 rounded-full bg-surface-low text-sm text-on-surface placeholder:text-outline focus:outline-none focus:ring-2 focus:ring-primary/20 transition"
        />
      </div>

      <!-- Mobile: App title (shown only on mobile to fill left side) -->
      <div class="md:hidden flex items-center gap-2">
        <div
          class="w-8 h-8 rounded-lg bg-gradient-to-br from-primary to-primary-container flex items-center justify-center"
        >
          <span class="material-symbols-outlined text-white text-base">local_cafe</span>
        </div>
        <span class="font-headline text-base font-extrabold text-primary">{{ t('sidebar.bgw_cafe') }}</span>
      </div>

      <!-- Right -->
      <div class="flex items-center gap-2 md:gap-3">
        <!-- Language toggle -->
        <button
          class="px-2.5 py-1 rounded-full bg-surface-low text-xs font-semibold text-on-surface-variant hover:bg-surface-high transition cursor-pointer"
          :title="locale === 'zh' ? 'Switch to English' : 'Switch to Chinese'"
          @click="toggleLocale()"
        >
          {{ locale === 'zh' ? 'EN' : '中文' }}
        </button>

        <!-- Notification bell -->
        <button class="relative p-2 rounded-full hover:bg-surface-low transition cursor-pointer">
          <span class="material-symbols-outlined text-on-surface-variant text-xl">notifications</span>
        </button>

        <!-- User dropdown -->
        <el-dropdown trigger="click" @command="handleCommand">
          <div class="flex items-center gap-3 cursor-pointer">
            <div class="text-right">
              <div class="text-sm font-semibold text-on-surface leading-tight">
                {{ authStore.user?.full_name || 'User' }}
              </div>
              <div class="text-xs text-outline leading-tight">{{ t('role.' + (authStore.user?.role || '')) }}</div>
            </div>
            <div class="w-9 h-9 rounded-full bg-primary-fixed flex items-center justify-center">
              <span class="text-primary font-bold text-sm">{{ (authStore.user?.full_name || 'U')[0] }}</span>
            </div>
          </div>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="profile">{{ t('header.profile') }}</el-dropdown-item>
              <el-dropdown-item divided command="logout">{{ t('header.logout') }}</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </div>
  </header>
</template>
