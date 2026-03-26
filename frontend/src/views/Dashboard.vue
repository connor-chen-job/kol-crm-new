<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { UserRole } from '@/types/user'
import { useI18n } from '@/i18n'
import client from '@/api/client'

const router = useRouter()
const authStore = useAuthStore()
const { t, locale } = useI18n()
const loading = ref(false)

const role = computed(() => authStore.user?.role)
const isAdmin = computed(() => role.value === UserRole.ADMIN)
const userName = computed(() => authStore.user?.full_name || 'User')

// Stats from real API
const myStats = ref({
  my_kols: 0,
  pending: 0,
  in_progress: 0,
  completed: 0,
  total_kols: 0,
  crawl_jobs: 0,
})

// Follow-ups from real API
const myFollowUps = ref<{ kol_name: string; status: string; last_update: string; kol_id: string }[]>([])

// Team members from real API (admin/users)
const teamMembers = ref<any[]>([])

const statusLabel: Record<string, string> = {
  pending: '待联系',
  contacted: '已联系',
  negotiating: '沟通中',
  agreed: '已合作',
  content_review: '内容审核',
  published: '已发布',
  paid: '已结算',
  on_hold: '暂搁置',
}

const statusColor: Record<string, string> = {
  pending: 'bg-amber-100 text-amber-700',
  contacted: 'bg-blue-100 text-blue-700',
  negotiating: 'bg-orange-100 text-orange-700',
  agreed: 'bg-emerald-100 text-emerald-700',
  content_review: 'bg-orange-100 text-orange-700',
  published: 'bg-emerald-100 text-emerald-700',
  paid: 'bg-emerald-100 text-emerald-700',
  on_hold: 'bg-red-100 text-red-700',
}

const roleLabels: Record<string, string> = {
  admin: 'Admin',
  regional_manager: 'Manager',
  bd_fulltime: 'BD',
  bd_parttime: 'BD',
}

const statCards = computed(() => [
  {
    key: 'my_kols',
    labelKey: 'dash.my_kols',
    icon: 'group',
    value: myStats.value.my_kols,
    iconBg: 'bg-primary-fixed',
    iconColor: 'text-primary',
    link: '/kols',
  },
  {
    key: 'pending',
    labelKey: 'dash.pending',
    icon: 'schedule',
    value: myStats.value.pending,
    iconBg: 'bg-amber-100',
    iconColor: 'text-amber-600',
    link: '/kols?status=pending',
  },
  {
    key: 'in_progress',
    labelKey: 'dash.in_progress',
    icon: 'chat',
    value: myStats.value.in_progress,
    iconBg: 'bg-blue-100',
    iconColor: 'text-blue-600',
    link: '/kols?status=in_progress',
  },
  {
    key: 'completed',
    labelKey: 'dash.completed',
    icon: 'check_circle',
    value: myStats.value.completed,
    iconBg: 'bg-emerald-100',
    iconColor: 'text-emerald-600',
    link: '/kols?status=completed',
  },
])

const adminCards = computed(() => [
  {
    key: 'total_kols',
    labelKey: 'dash.total_kols',
    icon: 'public',
    value: myStats.value.total_kols,
    iconBg: 'bg-slate-100',
    iconColor: 'text-slate-600',
  },
  {
    key: 'crawl_jobs',
    labelKey: 'dash.crawl_jobs',
    icon: 'bug_report',
    value: myStats.value.crawl_jobs,
    iconBg: 'bg-slate-100',
    iconColor: 'text-slate-600',
  },
])

onMounted(async () => {
  loading.value = true
  try {
    const { data } = await client.get('/dashboard/stats')
    myStats.value = {
      my_kols: data.my_kols ?? data.total_kols ?? 0,
      pending: data.pending ?? 0,
      in_progress: data.in_progress ?? 0,
      completed: data.completed ?? 0,
      total_kols: data.total_kols ?? 0,
      crawl_jobs: data.crawl_jobs ?? 0,
    }
  } catch {
    // API may not exist yet
  }

  try {
    const { data } = await client.get('/dashboard/my-followups')
    myFollowUps.value = data
  } catch {
    // Endpoint may not exist
  }

  // Fetch team members from admin API (only for admin/manager)
  if (isAdmin.value) {
    try {
      const { data } = await client.get('/admin/users')
      teamMembers.value = (data.items || []).map((u: any) => ({
        name: u.full_name,
        email: u.email,
        role: roleLabels[u.role] || u.role,
        region: u.region_id || '-',
        is_active: u.is_active,
      }))
    } catch {
      // May not have permission
    }
  }

  loading.value = false
})
</script>

<template>
  <div class="font-body">
    <!-- Hero Header -->
    <div class="mb-8">
      <h1 class="font-headline text-2xl md:text-3xl font-extrabold text-on-surface tracking-tight">
        {{ t('dash.greeting', { name: userName }) }}
      </h1>
      <p class="mt-1 text-on-surface-variant text-sm">{{ t('dash.subtitle') }}</p>
    </div>

    <!-- Stat Cards -->
    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5 mb-6">
      <div
        v-for="card in statCards"
        :key="card.key"
        class="bg-surface-card rounded-xl p-5 shadow-[0_20px_40px_rgba(77,65,223,0.04)] transition hover:shadow-[0_20px_40px_rgba(77,65,223,0.08)] cursor-pointer group"
        @click="router.push(card.link)"
      >
        <div class="flex items-start justify-between mb-4">
          <div :class="['w-10 h-10 rounded-xl flex items-center justify-center', card.iconBg]">
            <span :class="['material-symbols-outlined text-xl', card.iconColor]">{{ card.icon }}</span>
          </div>
          <span
            class="material-symbols-outlined text-lg text-outline-variant opacity-0 group-hover:opacity-100 transition"
            >arrow_forward</span
          >
        </div>
        <div class="text-xs text-on-surface-variant font-medium uppercase tracking-wider">{{ t(card.labelKey) }}</div>
        <div class="text-3xl font-extrabold font-headline text-on-surface mt-1">{{ card.value }}</div>
      </div>
    </div>

    <!-- Admin extra row -->
    <div v-if="isAdmin" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5 mb-8">
      <div
        v-for="card in adminCards"
        :key="card.key"
        class="bg-surface-card rounded-xl p-5 shadow-[0_20px_40px_rgba(77,65,223,0.04)]"
      >
        <div class="flex items-start justify-between mb-4">
          <div :class="['w-10 h-10 rounded-xl flex items-center justify-center', card.iconBg]">
            <span :class="['material-symbols-outlined text-xl', card.iconColor]">{{ card.icon }}</span>
          </div>
        </div>
        <div class="text-xs text-on-surface-variant font-medium uppercase tracking-wider">{{ t(card.labelKey) }}</div>
        <div class="text-3xl font-extrabold font-headline text-on-surface mt-1">{{ card.value }}</div>
      </div>
    </div>

    <!-- Team Members (Admin only, from real API) -->
    <div
      v-if="isAdmin && teamMembers.length > 0"
      class="bg-surface-card rounded-xl shadow-[0_20px_40px_rgba(77,65,223,0.04)] overflow-hidden mb-6"
    >
      <div class="px-6 py-4 flex items-center justify-between">
        <div>
          <h2 class="font-headline font-bold text-on-surface">
            {{ locale === 'zh' ? '团队成员' : 'Team Members' }}
          </h2>
          <p class="text-xs text-outline mt-0.5">{{ teamMembers.length }} {{ locale === 'zh' ? '人' : 'users' }}</p>
        </div>
        <button
          class="text-sm text-primary font-semibold hover:text-primary-container transition cursor-pointer"
          @click="router.push('/admin/users')"
        >
          {{ locale === 'zh' ? '管理' : 'Manage' }}
        </button>
      </div>
      <div class="overflow-x-auto">
        <table class="w-full">
          <thead>
            <tr class="text-left">
              <th class="px-6 py-3 text-[10px] font-semibold uppercase tracking-wider text-outline">
                {{ locale === 'zh' ? '成员' : 'Member' }}
              </th>
              <th class="px-4 py-3 text-[10px] font-semibold uppercase tracking-wider text-outline">
                {{ locale === 'zh' ? '角色' : 'Role' }}
              </th>
              <th class="px-4 py-3 text-[10px] font-semibold uppercase tracking-wider text-outline">
                {{ locale === 'zh' ? '区域' : 'Region' }}
              </th>
              <th class="px-4 py-3 text-[10px] font-semibold uppercase tracking-wider text-outline">
                {{ locale === 'zh' ? '状态' : 'Status' }}
              </th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="m in teamMembers" :key="m.email" class="hover:bg-surface-low transition">
              <td class="px-6 py-3">
                <div class="flex items-center gap-2">
                  <div class="w-7 h-7 rounded-full bg-primary-fixed flex items-center justify-center">
                    <span class="text-primary font-bold text-[10px]">{{ m.name[0] }}</span>
                  </div>
                  <div>
                    <span class="text-sm font-medium text-on-surface">{{ m.name }}</span>
                    <div class="text-[10px] text-outline">{{ m.email }}</div>
                  </div>
                </div>
              </td>
              <td class="px-4 py-3">
                <span class="text-xs text-on-surface-variant">{{ m.role }}</span>
              </td>
              <td class="px-4 py-3">
                <span
                  class="px-2 py-0.5 rounded text-[10px] font-bold uppercase bg-surface-low text-on-surface-variant"
                  >{{ m.region }}</span
                >
              </td>
              <td class="px-4 py-3">
                <div class="flex items-center gap-1.5">
                  <span :class="['w-2 h-2 rounded-full', m.is_active ? 'bg-emerald-500' : 'bg-slate-300']"></span>
                  <span class="text-xs" :class="m.is_active ? 'text-emerald-600' : 'text-slate-400'">
                    {{ m.is_active ? 'Active' : 'Inactive' }}
                  </span>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- My Follow-ups (only show if data exists) -->
    <div
      v-if="myFollowUps.length > 0"
      class="bg-surface-card rounded-xl shadow-[0_20px_40px_rgba(77,65,223,0.04)] overflow-hidden"
    >
      <div class="flex items-center justify-between px-6 py-5">
        <h2 class="font-headline text-lg font-bold text-on-surface">{{ t('dash.my_followups') }}</h2>
        <button
          class="text-sm text-primary font-semibold hover:text-primary-container transition cursor-pointer"
          @click="router.push('/kols')"
        >
          {{ t('dash.view_all_kols') }}
        </button>
      </div>

      <div>
        <div
          v-for="(item, idx) in myFollowUps"
          :key="idx"
          class="flex items-center justify-between px-6 py-4 hover:bg-surface-low transition cursor-pointer"
          :class="{ 'border-t border-outline-variant/30': idx > 0 }"
          @click="router.push(`/kols/${item.kol_id}`)"
        >
          <div class="flex items-center gap-3">
            <div class="w-9 h-9 rounded-full bg-primary-fixed flex items-center justify-center">
              <span class="text-primary font-bold text-xs">{{ item.kol_name[0] }}</span>
            </div>
            <span class="text-sm font-semibold text-on-surface">{{ item.kol_name }}</span>
          </div>
          <div class="flex items-center gap-4">
            <span
              :class="[
                'text-xs font-medium px-2.5 py-1 rounded-full',
                statusColor[item.status] || 'bg-slate-100 text-slate-600',
              ]"
            >
              {{ t('status.' + item.status) || item.status }}
            </span>
            <span class="text-xs text-outline">{{ item.last_update }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Empty state when no follow-ups -->
    <div
      v-if="myFollowUps.length === 0 && !loading"
      class="bg-surface-card rounded-xl shadow-[0_20px_40px_rgba(77,65,223,0.04)] overflow-hidden"
    >
      <div class="flex items-center justify-between px-6 py-5">
        <h2 class="font-headline text-lg font-bold text-on-surface">{{ t('dash.my_followups') }}</h2>
        <button
          class="text-sm text-primary font-semibold hover:text-primary-container transition cursor-pointer"
          @click="router.push('/kols')"
        >
          {{ t('dash.view_all_kols') }}
        </button>
      </div>
      <div class="px-6 py-12 text-center">
        <span class="material-symbols-outlined text-4xl text-outline-variant mb-2">inbox</span>
        <p class="text-sm text-outline">{{ t('dash.no_followups') }}</p>
      </div>
    </div>
  </div>
</template>
