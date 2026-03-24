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
  { email: 'bd@kol-crm.com', label: 'BD', role: 'bd_fulltime' },
  { email: 'part@kol-crm.com', label: 'PT', role: 'bd_parttime' },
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
  <header class="sticky top-0 z-30 bg-white/80 backdrop-blur-xl shadow-[0_20px_40px_rgba(77,65,223,0.06)] font-body">
    <div class="flex items-center justify-between h-16 px-4 md:px-8">
      <!-- Left: Search (hidden on mobile) -->
      <div class="relative hidden md:block">
        <span class="material-symbols-outlined absolute left-3.5 top-1/2 -translate-y-1/2 text-outline text-lg">search</span>
        <input
          type="text"
          :placeholder="t('header.search')"
          class="pl-10 pr-4 py-2.5 w-72 rounded-full bg-surface-low text-sm text-on-surface placeholder:text-outline focus:outline-none focus:ring-2 focus:ring-primary/20 transition"
        />
      </div>

      <!-- Mobile: App title (shown only on mobile to fill left side) -->
      <div class="md:hidden flex items-center gap-2">
        <div class="w-8 h-8 rounded-lg bg-primary flex items-center justify-center">
          <span class="material-symbols-outlined text-white text-base">hub</span>
        </div>
        <span class="font-headline text-base font-extrabold text-primary">KOL CRM</span>
      </div>

      <!-- Right -->
      <div class="flex items-center gap-2 md:gap-3">
        <!-- Demo role switcher (hidden on mobile) -->
        <template v-if="isDemo">
          <div class="hidden md:flex items-center gap-0.5 bg-surface-low rounded-full p-0.5">
            <button
              v-for="r in demoRoles"
              :key="r.email"
              @click="switchRole(r.email)"
              :class="[
                'px-2.5 py-1 rounded-full text-[11px] font-medium transition cursor-pointer',
                authStore.user?.role === r.role
                  ? 'bg-primary text-white shadow-sm'
                  : 'text-on-surface-variant hover:bg-white'
              ]"
            >
              {{ r.label }}
            </button>
          </div>
        </template>

        <!-- Language toggle -->
        <button
          @click="toggleLocale()"
          class="px-2.5 py-1 rounded-full bg-surface-low text-xs font-semibold text-on-surface-variant hover:bg-surface-high transition cursor-pointer"
          :title="locale === 'zh' ? 'Switch to English' : '切换到中文'"
        >
          {{ locale === 'zh' ? 'EN' : '中' }}
        </button>

        <!-- Notification bell -->
        <button class="relative p-2 rounded-full hover:bg-surface-low transition cursor-pointer">
          <span class="material-symbols-outlined text-on-surface-variant text-xl">notifications</span>
        </button>

        <!-- User dropdown -->
        <el-dropdown trigger="click" @command="handleCommand">
          <div class="flex items-center gap-3 cursor-pointer">
            <div class="text-right">
              <div class="text-sm font-semibold text-on-surface leading-tight">{{ authStore.user?.full_name || 'User' }}</div>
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
