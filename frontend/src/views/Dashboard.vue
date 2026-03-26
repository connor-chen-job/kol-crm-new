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
const isManager = computed(() => role.value === UserRole.ADMIN || role.value === UserRole.REGIONAL_MANAGER)
const userName = computed(() => authStore.user?.full_name || 'User')

// Team data (for Manager+ roles) — with region
const teamMembers = ref([
  { name: 'Ethan', role: 'BD', region: 'CN', new_kols_today: 3, pending: 5, in_progress: 8, completed: 3 },
  { name: 'Sophia', role: 'BD', region: 'CN', new_kols_today: 1, pending: 2, in_progress: 3, completed: 1 },
  { name: 'Lucas', role: 'BD', region: 'APAC', new_kols_today: 2, pending: 4, in_progress: 6, completed: 2 },
  { name: 'Mia', role: 'BD', region: 'APAC', new_kols_today: 0, pending: 1, in_progress: 2, completed: 0 },
  { name: 'Alex', role: 'BD', region: 'US', new_kols_today: 4, pending: 6, in_progress: 10, completed: 5 },
  { name: 'Olivia', role: 'BD', region: 'US', new_kols_today: 1, pending: 3, in_progress: 4, completed: 2 },
  { name: 'Jan', role: 'BD', region: 'EU', new_kols_today: 2, pending: 3, in_progress: 5, completed: 3 },
  { name: 'Yuki', role: 'BD', region: 'JP', new_kols_today: 1, pending: 2, in_progress: 3, completed: 1 },
])

// Region summary (Admin sees all, Manager sees own)
const regionSummary = computed(() => {
  const regions: Record<
    string,
    { total: number; new_today: number; pending: number; in_progress: number; completed: number }
  > = {}
  for (const m of teamMembers.value) {
    if (!regions[m.region]) regions[m.region] = { total: 0, new_today: 0, pending: 0, in_progress: 0, completed: 0 }
    regions[m.region].total++
    regions[m.region].new_today += m.new_kols_today
    regions[m.region].pending += m.pending
    regions[m.region].in_progress += m.in_progress
    regions[m.region].completed += m.completed
  }
  return Object.entries(regions).map(([region, data]) => ({ region, ...data }))
})

// For Manager: only show their region members
const filteredTeamMembers = computed(() => {
  if (isAdmin.value) return teamMembers.value
  const myRegion = authStore.user?.region_id
  if (!myRegion) return teamMembers.value
  return teamMembers.value.filter((m) => m.region === myRegion)
})

// Stats — personalized per role
const myStats = ref({
  my_kols: 0,
  pending: 0,
  in_progress: 0,
  completed: 0,
  total_kols: 0,
  crawl_jobs: 0,
})

// My follow-up list
const myFollowUps = ref<{ kol_name: string; status: string; last_update: string; kol_id: string }[]>([])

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
    // fallback
  }

  try {
    const { data } = await client.get('/dashboard/my-followups')
    myFollowUps.value = data
  } catch {
    // fallback
  }
  loading.value = false
})
</script>

<template>
  <div v-loading="loading" class="font-body">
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

    <!-- All Regions Overview (Admin only) -->
    <div v-if="isAdmin" class="mb-6">
      <h2 class="font-headline font-bold text-on-surface mb-3">
        {{ locale === 'zh' ? '各区域数据' : 'All Regions' }}
      </h2>
      <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-3">
        <div
          v-for="r in regionSummary"
          :key="r.region"
          class="bg-surface-card rounded-xl p-4 shadow-[0_20px_40px_rgba(77,65,223,0.04)] hover:shadow-[0_20px_40px_rgba(77,65,223,0.08)] transition"
        >
          <div class="flex items-center justify-between mb-2">
            <span class="text-sm font-bold text-on-surface">{{ r.region }}</span>
            <span class="text-xs text-outline">{{ r.total }} BD</span>
          </div>
          <div class="grid grid-cols-2 gap-2 text-center">
            <div class="bg-primary-fixed/30 rounded-lg py-1.5">
              <div class="text-lg font-extrabold font-headline text-primary">+{{ r.new_today }}</div>
              <div class="text-[9px] text-outline uppercase">{{ locale === 'zh' ? '今日' : 'Today' }}</div>
            </div>
            <div class="bg-amber-50 rounded-lg py-1.5">
              <div class="text-lg font-extrabold font-headline text-amber-600">{{ r.pending }}</div>
              <div class="text-[9px] text-outline uppercase">{{ locale === 'zh' ? '待联系' : 'Pending' }}</div>
            </div>
            <div class="bg-blue-50 rounded-lg py-1.5">
              <div class="text-lg font-extrabold font-headline text-blue-600">{{ r.in_progress }}</div>
              <div class="text-[9px] text-outline uppercase">{{ locale === 'zh' ? '跟进中' : 'Active' }}</div>
            </div>
            <div class="bg-emerald-50 rounded-lg py-1.5">
              <div class="text-lg font-extrabold font-headline text-emerald-600">{{ r.completed }}</div>
              <div class="text-[9px] text-outline uppercase">{{ locale === 'zh' ? '完成' : 'Done' }}</div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Manager: own region summary -->
    <div v-else-if="isManager" class="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
      <div class="bg-surface-card rounded-xl p-5 shadow-[0_20px_40px_rgba(77,65,223,0.04)]">
        <div class="text-xs text-outline uppercase tracking-wider font-medium">
          {{ locale === 'zh' ? '今日区域新增' : 'Region New Today' }}
        </div>
        <div class="text-3xl font-extrabold font-headline text-primary mt-1">
          +{{ regionSummary.find((r) => r.region === authStore.user?.region_id)?.new_today || 0 }}
        </div>
        <div class="text-xs text-on-surface-variant mt-1">{{ authStore.user?.region_id }} region</div>
      </div>
      <div class="bg-surface-card rounded-xl p-5 shadow-[0_20px_40px_rgba(77,65,223,0.04)]">
        <div class="text-xs text-outline uppercase tracking-wider font-medium">
          {{ locale === 'zh' ? '区域KOL总数' : 'Region Total KOLs' }}
        </div>
        <div class="text-3xl font-extrabold font-headline text-on-surface mt-1">{{ myStats.my_kols }}</div>
        <div class="text-xs text-emerald-600 mt-1">{{ locale === 'zh' ? '较昨日' : 'vs yesterday' }} +2.7%</div>
      </div>
      <div class="bg-surface-card rounded-xl p-5 shadow-[0_20px_40px_rgba(77,65,223,0.04)]">
        <div class="text-xs text-outline uppercase tracking-wider font-medium">
          {{ locale === 'zh' ? '区域待联系' : 'Region Pending' }}
        </div>
        <div class="text-3xl font-extrabold font-headline text-amber-600 mt-1">
          {{ regionSummary.find((r) => r.region === authStore.user?.region_id)?.pending || 0 }}
        </div>
        <div class="text-xs text-on-surface-variant mt-1">{{ locale === 'zh' ? '需尽快处理' : 'Needs attention' }}</div>
      </div>
      <div class="bg-surface-card rounded-xl p-5 shadow-[0_20px_40px_rgba(77,65,223,0.04)]">
        <div class="text-xs text-outline uppercase tracking-wider font-medium">
          {{ locale === 'zh' ? '本周完成' : 'Completed This Week' }}
        </div>
        <div class="text-3xl font-extrabold font-headline text-emerald-600 mt-1">
          {{ regionSummary.find((r) => r.region === authStore.user?.region_id)?.completed || 0 }}
        </div>
        <div class="text-xs text-on-surface-variant mt-1">{{ locale === 'zh' ? '目标 15' : 'Target 15' }}</div>
      </div>
    </div>

    <!-- Team Overview (Manager+) -->
    <div
      v-if="isManager"
      class="bg-surface-card rounded-xl shadow-[0_20px_40px_rgba(77,65,223,0.04)] overflow-hidden mb-6"
    >
      <div class="px-6 py-4 flex items-center justify-between">
        <div>
          <h2 class="font-headline font-bold text-on-surface">
            {{ locale === 'zh' ? '团队看板' : 'Team Overview' }}
          </h2>
          <p class="text-xs text-outline mt-0.5">
            {{
              isAdmin
                ? locale === 'zh'
                  ? '全部区域 · BD/PT 人员'
                  : 'All regions · BD/PT members'
                : locale === 'zh'
                  ? (authStore.user?.region_id || '') + ' 区域 · BD/PT 人员'
                  : (authStore.user?.region_id || '') + ' region · BD/PT members'
            }}
          </p>
        </div>
        <span class="text-xs text-outline"
          >{{ filteredTeamMembers.length }} {{ locale === 'zh' ? '人' : 'members' }}</span
        >
      </div>
      <div class="overflow-x-auto">
        <table class="w-full">
          <thead>
            <tr class="text-left">
              <th class="px-6 py-3 text-[10px] font-semibold uppercase tracking-wider text-outline whitespace-nowrap">
                {{ locale === 'zh' ? '成员' : 'Member' }}
              </th>
              <th class="px-4 py-3 text-[10px] font-semibold uppercase tracking-wider text-outline">
                {{ locale === 'zh' ? '区域' : 'Region' }}
              </th>
              <th class="px-4 py-3 text-[10px] font-semibold uppercase tracking-wider text-outline">
                {{ locale === 'zh' ? '角色' : 'Role' }}
              </th>
              <th class="px-4 py-3 text-[10px] font-semibold uppercase tracking-wider text-outline text-center">
                {{ locale === 'zh' ? '今日新增' : 'New Today' }}
              </th>
              <th class="px-4 py-3 text-[10px] font-semibold uppercase tracking-wider text-outline text-center">
                {{ locale === 'zh' ? '待联系' : 'Pending' }}
              </th>
              <th class="px-4 py-3 text-[10px] font-semibold uppercase tracking-wider text-outline text-center">
                {{ locale === 'zh' ? '跟进中' : 'In Progress' }}
              </th>
              <th class="px-4 py-3 text-[10px] font-semibold uppercase tracking-wider text-outline text-center">
                {{ locale === 'zh' ? '已完成' : 'Done' }}
              </th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="m in filteredTeamMembers" :key="m.name" class="hover:bg-surface-low transition">
              <td class="px-6 py-3">
                <div class="flex items-center gap-2">
                  <div class="w-7 h-7 rounded-full bg-primary-fixed flex items-center justify-center">
                    <span class="text-primary font-bold text-[10px]">{{ m.name[0] }}</span>
                  </div>
                  <span class="text-sm font-medium text-on-surface">{{ m.name }}</span>
                </div>
              </td>
              <td class="px-4 py-3">
                <span
                  class="px-2 py-0.5 rounded text-[10px] font-bold uppercase bg-surface-low text-on-surface-variant"
                  >{{ m.region }}</span
                >
              </td>
              <td class="px-4 py-3">
                <span class="text-xs text-on-surface-variant">{{ m.role }}</span>
              </td>
              <td class="px-4 py-3 text-center">
                <span :class="['text-sm font-bold', m.new_kols_today > 0 ? 'text-primary' : 'text-outline']">
                  {{ m.new_kols_today > 0 ? '+' + m.new_kols_today : '0' }}
                </span>
              </td>
              <td class="px-4 py-3 text-center">
                <span class="text-sm font-medium text-amber-600">{{ m.pending }}</span>
              </td>
              <td class="px-4 py-3 text-center">
                <span class="text-sm font-medium text-blue-600">{{ m.in_progress }}</span>
              </td>
              <td class="px-4 py-3 text-center">
                <span class="text-sm font-medium text-emerald-600">{{ m.completed }}</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- My Follow-ups -->
    <div class="bg-surface-card rounded-xl shadow-[0_20px_40px_rgba(77,65,223,0.04)] overflow-hidden">
      <div class="flex items-center justify-between px-6 py-5">
        <h2 class="font-headline text-lg font-bold text-on-surface">{{ t('dash.my_followups') }}</h2>
        <button
          class="text-sm text-primary font-semibold hover:text-primary-container transition cursor-pointer"
          @click="router.push('/kols')"
        >
          {{ t('dash.view_all_kols') }}
        </button>
      </div>

      <div v-if="myFollowUps.length > 0">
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

      <div v-else-if="!loading" class="px-6 py-12 text-center">
        <span class="material-symbols-outlined text-4xl text-outline-variant mb-2">inbox</span>
        <p class="text-sm text-outline">{{ t('dash.no_followups') }}</p>
      </div>
    </div>
  </div>
</template>
