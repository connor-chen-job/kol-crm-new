<script setup lang="ts">
import { ref, computed, onMounted, watch, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { UserRole } from '@/types/user'
import { useI18n } from '@/i18n'
import client from '@/api/client'
import * as echarts from 'echarts/core'
import { MapChart, EffectScatterChart } from 'echarts/charts'
import { TooltipComponent, GeoComponent, VisualMapComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'

echarts.use([MapChart, EffectScatterChart, TooltipComponent, GeoComponent, VisualMapComponent, CanvasRenderer])

const router = useRouter()
const authStore = useAuthStore()
const { t, locale } = useI18n()
const loading = ref(false)

const role = computed(() => authStore.user?.role)
const isAdmin = computed(() => role.value === UserRole.ADMIN)
const userName = computed(() => authStore.user?.full_name || 'User')

const activeTab = ref('overview')

// Admin overview data
const adminOverview = ref<any>(null)
const overviewPeriod = ref('week')

async function fetchAdminOverview() {
  try {
    const { data } = await client.get(`/dashboard/admin-overview?period=${overviewPeriod.value}`)
    adminOverview.value = data
  } catch {
    // endpoint may not exist yet
  }
}

function setOverviewPeriod(p: string) {
  overviewPeriod.value = p
  fetchAdminOverview()
}

// Region → map coordinates (lon, lat)
const regionCoords: Record<string, [number, number]> = {
  CN: [104, 35],
  OC: [134, -25],
  JP: [139, 36],
  SA: [78, 22],
  IDN: [118, -2],
  VN: [108, 16],
  CIS: [68, 55],
  TR: [35, 39],
  PK: [70, 30],
  AF: [25, 0],
  ZA: [25, -30],
  FR: [2, 47],
  DE: [10, 51],
  EU: [15, 50],
  US: [-98, 39],
  AR: [-64, -34],
  BR: [-51, -14],
  Other: [0, 0],
}

const mapRef = ref<HTMLDivElement | null>(null)
let mapChart: echarts.ECharts | null = null
let mapRegistered = false

async function initMap() {
  if (!mapRef.value || !adminOverview.value?.region_stats) return

  if (!mapRegistered) {
    try {
      const resp = await fetch('/world.json')
      const worldJson = await resp.json()
      echarts.registerMap('world', worldJson)
      mapRegistered = true
    } catch {
      return
    }
  }

  if (mapChart) {
    mapChart.dispose()
  }
  mapChart = echarts.init(mapRef.value)

  const scatterData = (adminOverview.value.region_stats as any[])
    .filter((r: any) => regionCoords[r.region_code] && r.total_kols > 0)
    .map((r: any) => ({
      name: `${r.region_code} — ${r.region_name}`,
      value: [...regionCoords[r.region_code], r.total_kols],
      total: r.total_kols,
      newKols: r.new_kols,
      whitelisted: r.whitelisted,
      followups: r.followups,
    }))

  const maxVal = Math.max(...scatterData.map((d: any) => d.total), 1)

  mapChart.setOption({
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(255,255,255,0.96)',
      borderColor: '#e7e5e4',
      borderWidth: 1,
      textStyle: { color: '#44403c', fontSize: 12 },
      formatter: (params: any) => {
        const d = params.data
        if (!d) return ''
        return `<strong>${d.name}</strong><br/>
          KOL: <strong>${d.total}</strong><br/>
          ${t('dash.col_new_kols')}: ${d.newKols}<br/>
          ${t('dash.col_whitelisted')}: ${d.whitelisted}<br/>
          ${t('dash.col_followups')}: ${d.followups}`
      },
    },
    geo: {
      map: 'world',
      roam: false,
      silent: true,
      itemStyle: { areaColor: '#f5f5f4', borderColor: '#d6d3d1', borderWidth: 0.5 },
      emphasis: { disabled: true },
      top: 20, bottom: 20, left: 20, right: 20,
    },
    series: [
      {
        type: 'effectScatter',
        coordinateSystem: 'geo',
        data: scatterData,
        symbolSize: (val: number[]) => Math.max(8, Math.min(40, (val[2] / maxVal) * 40)),
        showEffectOn: 'render',
        rippleEffect: { brushType: 'stroke', scale: 3, period: 4 },
        itemStyle: { color: '#855300', shadowBlur: 10, shadowColor: 'rgba(133,83,0,0.3)' },
        label: {
          show: true,
          position: 'top',
          formatter: (params: any) => params.data.name.split(' — ')[0],
          fontSize: 10,
          fontWeight: 'bold',
          color: '#855300',
        },
      },
    ],
  })
}

watch(adminOverview, () => {
  if (activeTab.value === 'region' && adminOverview.value) {
    nextTick(() => initMap())
  }
})

const totalStatusCount = computed(() => {
  if (!adminOverview.value?.status_funnel) return 0
  return Object.values(adminOverview.value.status_funnel as Record<string, number>).reduce((a: number, b: number) => a + b, 0)
})

function statusPercent(count: number): number {
  if (!totalStatusCount.value) return 0
  return Math.round((count / totalStatusCount.value) * 100)
}

// Stats from real API
const myStats = ref({
  my_kols: 0,
  pending: 0,
  in_progress: 0,
  completed: 0,
  rejected: 0,
  total_kols: 0,
  crawl_jobs: 0,
  status_breakdown: {} as Record<string, number>,
  payfi_trading: {
    total_whitelisted: 0,
    meme_count: 0,
    card_count: 0,
    future_count: 0,
    avg_meme_rate: 0,
    avg_futures_rate: 0,
  },
})

// Follow-ups from real API
const myFollowUps = ref<{ kol_name: string; status: string; last_update: string; kol_id: string }[]>([])

// Weekly region stats
const weeklyRegionStats = ref<
  { region_code: string; region_name: string; kols_added_this_week: number; followups_this_week: number }[]
>([])

// Team members from real API (admin/users)
const teamMembers = ref<any[]>([])

function statusLabel(key: string): string {
  return t('status.short.' + key)
}
function statusFullLabel(key: string): string {
  return t('status.' + key)
}

const allStatuses = ['yet_assigned_bd', 'assigned_bd', 'contacted', 'responded', 'confirmed', 'whitelisted', 'rejected']

const statusColor: Record<string, string> = {
  yet_assigned_bd: 'bg-stone-100 text-stone-600',
  assigned_bd: 'bg-amber-100 text-amber-800',
  contacted: 'bg-amber-100 text-amber-800',
  responded: 'bg-primary-fixed text-amber-900',
  confirmed: 'bg-secondary-fixed/30 text-secondary',
  whitelisted: 'bg-emerald-100 text-emerald-800',
  rejected: 'bg-red-100 text-red-800',
}

function roleLabel(key: string): string {
  return t('role.' + key)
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
])

const adminCards = computed(() => [
  {
    key: 'total_kols',
    labelKey: 'dash.total_kols',
    icon: 'public',
    value: myStats.value.total_kols,
    iconBg: 'bg-stone-100',
    iconColor: 'text-stone-600',
  },
  {
    key: 'crawl_jobs',
    labelKey: 'dash.crawl_jobs',
    icon: 'bug_report',
    value: myStats.value.crawl_jobs,
    iconBg: 'bg-stone-100',
    iconColor: 'text-stone-600',
  },
])

onMounted(async () => {
  loading.value = true

  const statsPromise = client.get('/dashboard/stats').then(({ data }) => {
    myStats.value = {
      my_kols: data.my_kols ?? data.total_kols ?? 0,
      pending: data.pending ?? 0,
      in_progress: data.in_progress ?? 0,
      completed: data.completed ?? 0,
      rejected: data.rejected ?? 0,
      total_kols: data.total_kols ?? 0,
      crawl_jobs: data.crawl_jobs ?? 0,
      status_breakdown: data.status_breakdown ?? {},
      payfi_trading: data.payfi_trading ?? {
        total_whitelisted: 0,
        meme_count: 0,
        card_count: 0,
        future_count: 0,
        avg_meme_rate: 0,
        avg_futures_rate: 0,
      },
    }
  }).catch(() => {})

  const followupsPromise = client.get('/dashboard/my-followups').then(({ data }) => {
    myFollowUps.value = data
  }).catch(() => {})

  const regionPromise = client.get('/dashboard/weekly-region-stats').then(({ data }) => {
    weeklyRegionStats.value = data
  }).catch(() => {})

  const promises: Promise<any>[] = [statsPromise, followupsPromise, regionPromise]

  // Fetch team members from admin API (only for admin/manager)
  if (isAdmin.value) {
    const teamPromise = client.get('/admin/users').then(({ data }) => {
      teamMembers.value = (data.items || []).map((u: any) => ({
        name: u.full_name,
        email: u.email,
        role: roleLabel(u.role) || u.role,
        region: u.region_id || '-',
        is_active: u.is_active,
      }))
    }).catch(() => {})
    promises.push(teamPromise)

    promises.push(fetchAdminOverview())
  }

  await Promise.all(promises)
  loading.value = false
})
</script>

<template>
  <div class="font-body">
    <!-- Hero Header -->
    <div class="mb-8">
      <p class="text-[10px] uppercase tracking-widest font-bold text-on-surface-variant mb-2">
        {{ t('dash.dashboard_label') }}
      </p>
      <h1 class="font-headline text-3xl md:text-4xl font-extrabold text-on-surface tracking-tight">
        {{ t('dash.overview_metrics') }}
      </h1>
      <p class="mt-1 text-on-surface-variant text-sm">
        {{ t('dash.greeting', { name: userName }) }} &mdash; {{ t('dash.subtitle') }}
      </p>
    </div>

    <!-- Tabs (admin only) -->
    <div v-if="isAdmin" class="flex items-center gap-2 mb-6">
      <button
        :class="[
          'px-5 py-2 rounded-full text-sm font-semibold transition cursor-pointer',
          activeTab === 'overview'
            ? 'bg-primary text-white shadow-md shadow-primary/20'
            : 'bg-surface-low text-on-surface-variant hover:bg-surface-high',
        ]"
        @click="activeTab = 'overview'"
      >
        {{ t('dash.tab_overview') }}
      </button>
      <button
        :class="[
          'px-5 py-2 rounded-full text-sm font-semibold transition cursor-pointer',
          activeTab === 'region'
            ? 'bg-primary text-white shadow-md shadow-primary/20'
            : 'bg-surface-low text-on-surface-variant hover:bg-surface-high',
        ]"
        @click="activeTab = 'region'; fetchAdminOverview()"
      >
        {{ t('dash.tab_region') }}
      </button>
    </div>

    <!-- Overview Tab -->
    <div v-if="activeTab === 'overview'">

    <!-- Stat Cards -->
    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5 mb-6">
      <div
        v-for="card in statCards"
        :key="card.key"
        class="bg-surface-card rounded-xl p-5 shadow-[0_20px_40px_rgba(133,83,0,0.04)] transition hover:shadow-[0_20px_40px_rgba(133,83,0,0.08)] hover:scale-[1.01] cursor-pointer group"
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
        class="bg-surface-card rounded-xl p-5 shadow-[0_20px_40px_rgba(133,83,0,0.04)]"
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

    <!-- PayFi / Trading BD Stats -->
    <div class="mb-6">
      <h2 class="font-headline text-lg font-bold text-on-surface mb-4">{{ t('dash.payfi_trading') }}</h2>
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5 mb-4">
        <div class="bg-surface-card rounded-xl p-5 shadow-[0_20px_40px_rgba(133,83,0,0.04)]">
          <div class="flex items-start justify-between mb-4">
            <div class="w-10 h-10 rounded-xl flex items-center justify-center bg-emerald-100">
              <span class="material-symbols-outlined text-xl text-emerald-600">verified</span>
            </div>
          </div>
          <div class="text-xs text-on-surface-variant font-medium uppercase tracking-wider">
            {{ t('dash.total_whitelisted') }}
          </div>
          <div class="text-3xl font-extrabold font-headline text-on-surface mt-1">
            {{ myStats.payfi_trading.total_whitelisted }}
          </div>
        </div>
        <div class="bg-surface-card rounded-xl p-5 shadow-[0_20px_40px_rgba(133,83,0,0.04)]">
          <div class="flex items-start justify-between mb-4">
            <div class="w-10 h-10 rounded-xl flex items-center justify-center bg-primary-fixed">
              <span class="material-symbols-outlined text-xl text-primary">rocket_launch</span>
            </div>
          </div>
          <div class="text-xs text-on-surface-variant font-medium uppercase tracking-wider">{{ t('dash.meme') }}</div>
          <div class="text-3xl font-extrabold font-headline text-on-surface mt-1">
            {{ myStats.payfi_trading.meme_count }}
          </div>
          <div v-if="myStats.payfi_trading.avg_meme_rate" class="text-xs text-outline mt-1">
            {{ t('dash.avg_rate') }}{{ myStats.payfi_trading.avg_meme_rate.toFixed(2) }}%
          </div>
        </div>
        <div class="bg-surface-card rounded-xl p-5 shadow-[0_20px_40px_rgba(133,83,0,0.04)]">
          <div class="flex items-start justify-between mb-4">
            <div class="w-10 h-10 rounded-xl flex items-center justify-center bg-secondary-fixed">
              <span class="material-symbols-outlined text-xl text-secondary">credit_card</span>
            </div>
          </div>
          <div class="text-xs text-on-surface-variant font-medium uppercase tracking-wider">{{ t('dash.card') }}</div>
          <div class="text-3xl font-extrabold font-headline text-on-surface mt-1">
            {{ myStats.payfi_trading.card_count }}
          </div>
        </div>
        <div class="bg-surface-card rounded-xl p-5 shadow-[0_20px_40px_rgba(133,83,0,0.04)]">
          <div class="flex items-start justify-between mb-4">
            <div class="w-10 h-10 rounded-xl flex items-center justify-center bg-orange-100">
              <span class="material-symbols-outlined text-xl text-orange-600">trending_up</span>
            </div>
          </div>
          <div class="text-xs text-on-surface-variant font-medium uppercase tracking-wider">
            {{ t('dash.futures') }}
          </div>
          <div class="text-3xl font-extrabold font-headline text-on-surface mt-1">
            {{ myStats.payfi_trading.future_count }}
          </div>
          <div v-if="myStats.payfi_trading.avg_futures_rate" class="text-xs text-outline mt-1">
            {{ t('dash.avg_rate') }}{{ myStats.payfi_trading.avg_futures_rate.toFixed(2) }}%
          </div>
        </div>
      </div>
    </div>

    <!-- Status Breakdown -->
    <div class="mb-6">
      <h2 class="font-headline text-lg font-bold text-on-surface mb-4">{{ t('dash.status_breakdown') }}</h2>
      <div class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-7 gap-3">
        <div
          v-for="s in allStatuses"
          :key="s"
          class="bg-surface-card rounded-xl p-4 shadow-[0_20px_40px_rgba(133,83,0,0.04)] hover:shadow-[0_20px_40px_rgba(133,83,0,0.08)] hover:scale-[1.02] transition cursor-pointer"
          @click="router.push(`/kols?collab_status=${s}`)"
        >
          <span
            :class="[
              'inline-block text-xs font-medium px-2 py-0.5 rounded-full mb-2',
              statusColor[s] || 'bg-stone-100 text-stone-600',
            ]"
            :title="statusFullLabel(s)"
          >
            {{ statusLabel(s) }}
          </span>
          <div class="text-2xl font-extrabold font-headline text-on-surface">
            {{ myStats.status_breakdown[s] || 0 }}
          </div>
        </div>
      </div>
    </div>

    <!-- Weekly Region Stats — Bento Cards -->
    <div class="mb-6">
      <div class="flex items-center justify-between mb-4">
        <div>
          <h2 class="font-headline text-lg font-bold text-on-surface">{{ t('dash.weekly_region') }}</h2>
          <p class="text-xs text-on-surface-variant mt-0.5">{{ t('dash.weekly_region_desc') }}</p>
        </div>
        <span class="text-xs font-bold text-outline uppercase tracking-wider">{{ t('dash.this_week') }}</span>
      </div>
      <div v-if="weeklyRegionStats.length" class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-6 gap-3">
        <div
          v-for="row in weeklyRegionStats"
          :key="row.region_code"
          class="bg-surface-card rounded-xl p-4 shadow-[0_20px_40px_rgba(133,83,0,0.04)] hover:shadow-[0_20px_40px_rgba(133,83,0,0.08)] hover:scale-[1.02] transition group cursor-default"
        >
          <!-- Region header -->
          <div class="flex items-center gap-2 mb-3">
            <div class="w-8 h-8 rounded-lg bg-primary-fixed flex items-center justify-center">
              <span class="text-primary font-extrabold text-[10px]">{{ row.region_code }}</span>
            </div>
            <span class="text-xs font-medium text-on-surface-variant truncate">{{ row.region_name }}</span>
          </div>
          <!-- Stats row -->
          <div class="flex items-end justify-between">
            <div>
              <div class="text-[10px] text-outline uppercase tracking-wider font-medium">
                {{ t('dash.col_kols_added') }}
              </div>
              <div class="text-2xl font-extrabold font-headline text-on-surface leading-none mt-0.5">
                {{ row.kols_added_this_week }}
              </div>
            </div>
            <div class="text-right">
              <div class="text-[10px] text-outline uppercase tracking-wider font-medium">
                {{ t('dash.col_followups_week') }}
              </div>
              <div
                :class="[
                  'text-2xl font-extrabold font-headline leading-none mt-0.5',
                  row.followups_this_week > 0 ? 'text-primary' : 'text-on-surface-variant',
                ]"
              >
                {{ row.followups_this_week }}
              </div>
            </div>
          </div>
        </div>
      </div>
      <div v-else class="bg-surface-card rounded-xl p-8 shadow-[0_20px_40px_rgba(133,83,0,0.04)] text-center">
        <span class="material-symbols-outlined text-3xl text-outline-variant">public</span>
        <p class="text-sm text-outline mt-2">{{ t('dash.no_weekly_data') }}</p>
      </div>
    </div>

    <!-- Team Members (Admin only, from real API) -->
    <div
      v-if="isAdmin && teamMembers.length > 0"
      class="bg-surface-card rounded-xl shadow-[0_20px_40px_rgba(133,83,0,0.04)] overflow-hidden mb-6"
    >
      <div class="px-6 py-4 flex items-center justify-between">
        <div>
          <h2 class="font-headline font-bold text-on-surface">{{ t('dash.team_members') }}</h2>
          <p class="text-xs text-outline mt-0.5">{{ t('dash.users_count', { n: teamMembers.length }) }}</p>
        </div>
        <button
          class="text-sm text-primary font-semibold hover:text-primary-container transition cursor-pointer"
          @click="router.push('/admin/users')"
        >
          {{ t('dash.manage') }}
        </button>
      </div>
      <div class="overflow-x-auto">
        <table class="w-full">
          <thead>
            <tr class="text-left">
              <th class="px-6 py-3 text-[10px] font-bold uppercase tracking-wider text-outline">
                {{ t('dash.col_member') }}
              </th>
              <th class="px-4 py-3 text-[10px] font-bold uppercase tracking-wider text-outline">
                {{ t('dash.col_role') }}
              </th>
              <th class="px-4 py-3 text-[10px] font-bold uppercase tracking-wider text-outline">
                {{ t('dash.col_region') }}
              </th>
              <th class="px-4 py-3 text-[10px] font-bold uppercase tracking-wider text-outline">
                {{ t('dash.col_status') }}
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
                    {{ m.is_active ? t('dash.active') : t('dash.inactive') }}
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
      class="bg-surface-card rounded-xl shadow-[0_20px_40px_rgba(133,83,0,0.04)] overflow-hidden"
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
      class="bg-surface-card rounded-xl shadow-[0_20px_40px_rgba(133,83,0,0.04)] overflow-hidden"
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

    </div><!-- end overview tab -->

    <!-- Region Board Tab (admin only) -->
    <div v-if="activeTab === 'region' && isAdmin">
      <!-- Period Selector -->
      <div class="flex items-center gap-2 mb-6">
        <button
          v-for="p in [{ key: 'week', label: t('dash.period_week') }, { key: 'month', label: t('dash.period_month') }, { key: 'all', label: t('dash.period_all') }]"
          :key="p.key"
          :class="[
            'px-4 py-2 rounded-full text-sm font-medium transition cursor-pointer',
            overviewPeriod === p.key
              ? 'bg-primary text-white shadow-md shadow-primary/20'
              : 'bg-surface-low text-on-surface-variant hover:bg-surface-high',
          ]"
          @click="setOverviewPeriod(p.key)"
        >
          {{ p.label }}
        </button>
      </div>

      <!-- World Map -->
      <div v-if="adminOverview" class="mb-6">
        <div class="bg-surface-card rounded-xl shadow-[0_20px_40px_rgba(133,83,0,0.04)] overflow-hidden">
          <div class="px-6 py-4">
            <h2 class="font-headline font-bold text-on-surface">{{ t('dash.region_map') }}</h2>
            <p class="text-xs text-on-surface-variant mt-0.5">{{ t('dash.region_map_desc') }}</p>
          </div>
          <div ref="mapRef" class="w-full" style="height: 420px"></div>
        </div>
      </div>

      <!-- Region Stats Table -->
      <div v-if="adminOverview" class="mb-6">
        <div class="bg-surface-card rounded-xl shadow-[0_20px_40px_rgba(133,83,0,0.04)] overflow-hidden">
          <div class="px-6 py-4">
            <h2 class="font-headline font-bold text-on-surface">{{ t('dash.region_table_title') }}</h2>
          </div>
          <div class="overflow-x-auto">
            <table class="w-full">
              <thead>
                <tr class="text-left">
                  <th class="px-6 py-3 text-[10px] font-bold uppercase tracking-wider text-outline">{{ t('dash.col_region') }}</th>
                  <th class="px-4 py-3 text-[10px] font-bold uppercase tracking-wider text-outline">{{ t('dash.col_total_kols') }}</th>
                  <th class="px-4 py-3 text-[10px] font-bold uppercase tracking-wider text-outline">{{ t('dash.col_new_kols') }}</th>
                  <th class="px-4 py-3 text-[10px] font-bold uppercase tracking-wider text-outline">{{ t('dash.col_followups') }}</th>
                  <th class="px-4 py-3 text-[10px] font-bold uppercase tracking-wider text-outline">{{ t('dash.col_whitelisted') }}</th>
                  <th class="px-4 py-3 text-[10px] font-bold uppercase tracking-wider text-outline">{{ t('dash.col_bd_count') }}</th>
                  <th class="px-4 py-3 text-[10px] font-bold uppercase tracking-wider text-outline">{{ t('dash.col_conversion') }}</th>
                </tr>
              </thead>
              <tbody>
                <tr
                  v-for="row in (adminOverview.region_stats || [])"
                  :key="row.region_code"
                  class="hover:bg-surface-low transition"
                >
                  <td class="px-6 py-3">
                    <div class="flex items-center gap-2">
                      <div class="w-8 h-8 rounded-lg bg-primary-fixed flex items-center justify-center">
                        <span class="text-primary font-extrabold text-[10px]">{{ row.region_code }}</span>
                      </div>
                      <span class="text-sm font-medium text-on-surface">{{ row.region_name }}</span>
                    </div>
                  </td>
                  <td class="px-4 py-3 text-sm font-bold text-on-surface">{{ row.total_kols ?? 0 }}</td>
                  <td class="px-4 py-3 text-sm text-on-surface-variant">{{ row.new_kols ?? 0 }}</td>
                  <td class="px-4 py-3 text-sm text-on-surface-variant">{{ row.followups ?? 0 }}</td>
                  <td class="px-4 py-3 text-sm text-on-surface-variant">{{ row.whitelisted ?? 0 }}</td>
                  <td class="px-4 py-3 text-sm text-on-surface-variant">{{ row.bd_count ?? 0 }}</td>
                  <td class="px-4 py-3 text-sm text-on-surface-variant">{{ row.conversion_rate ? (row.conversion_rate * 100).toFixed(1) + '%' : '-' }}</td>
                </tr>
              </tbody>
            </table>
          </div>
          <div v-if="!adminOverview.region_stats?.length" class="px-6 py-8 text-center">
            <span class="material-symbols-outlined text-3xl text-outline-variant">public</span>
            <p class="text-sm text-outline mt-2">{{ t('dash.no_weekly_data') }}</p>
          </div>
        </div>
      </div>

      <!-- BD Leaderboard -->
      <div v-if="adminOverview?.bd_leaderboard?.length" class="mb-6">
        <div class="bg-surface-card rounded-xl shadow-[0_20px_40px_rgba(133,83,0,0.04)] overflow-hidden">
          <div class="px-6 py-4">
            <h2 class="font-headline font-bold text-on-surface">{{ t('dash.bd_leaderboard') }}</h2>
          </div>
          <div class="overflow-x-auto">
            <table class="w-full">
              <thead>
                <tr class="text-left">
                  <th class="px-6 py-3 text-[10px] font-bold uppercase tracking-wider text-outline">#</th>
                  <th class="px-4 py-3 text-[10px] font-bold uppercase tracking-wider text-outline">{{ t('dash.col_bd_name') }}</th>
                  <th class="px-4 py-3 text-[10px] font-bold uppercase tracking-wider text-outline">{{ t('dash.col_bd_kols') }}</th>
                  <th class="px-4 py-3 text-[10px] font-bold uppercase tracking-wider text-outline">{{ t('dash.col_bd_followups') }}</th>
                  <th class="px-4 py-3 text-[10px] font-bold uppercase tracking-wider text-outline">{{ t('dash.col_bd_whitelisted') }}</th>
                </tr>
              </thead>
              <tbody>
                <tr
                  v-for="(bd, idx) in adminOverview.bd_leaderboard"
                  :key="bd.name"
                  class="hover:bg-surface-low transition"
                >
                  <td class="px-6 py-3">
                    <span
                      :class="[
                        'inline-flex items-center justify-center w-6 h-6 rounded-full text-xs font-bold',
                        idx === 0 ? 'bg-amber-100 text-amber-800' : idx === 1 ? 'bg-stone-100 text-stone-600' : idx === 2 ? 'bg-orange-100 text-orange-700' : 'text-outline',
                      ]"
                    >{{ idx + 1 }}</span>
                  </td>
                  <td class="px-4 py-3">
                    <span class="text-sm font-medium text-on-surface">{{ bd.name }}</span>
                  </td>
                  <td class="px-4 py-3 text-sm font-bold text-on-surface">{{ bd.total_kols ?? 0 }}</td>
                  <td class="px-4 py-3 text-sm text-on-surface-variant">{{ bd.followups ?? 0 }}</td>
                  <td class="px-4 py-3 text-sm text-on-surface-variant">{{ bd.whitelisted ?? 0 }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- Status Funnel -->
      <div v-if="adminOverview?.status_funnel" class="mb-6">
        <div class="bg-surface-card rounded-xl shadow-[0_20px_40px_rgba(133,83,0,0.04)] p-6">
          <h2 class="font-headline font-bold text-on-surface mb-4">{{ t('dash.status_funnel') }}</h2>
          <div class="space-y-3">
            <div
              v-for="s in allStatuses"
              :key="'funnel-' + s"
              class="flex items-center gap-3 cursor-pointer hover:bg-surface-low rounded-lg px-2 py-1.5 transition"
              @click="router.push(`/kols?collab_status=${s}`)"
            >
              <span
                :class="[
                  'inline-block text-xs font-medium px-2.5 py-0.5 rounded-full min-w-[72px] text-center',
                  statusColor[s] || 'bg-stone-100 text-stone-600',
                ]"
              >
                {{ statusLabel(s) }}
              </span>
              <div class="flex-1 h-5 bg-surface-low rounded-full overflow-hidden">
                <div
                  :class="[
                    'h-full rounded-full transition-all duration-500',
                    s === 'whitelisted' ? 'bg-emerald-400' : s === 'rejected' ? 'bg-red-300' : 'bg-primary/60',
                  ]"
                  :style="{ width: statusPercent(adminOverview.status_funnel[s] || 0) + '%' }"
                ></div>
              </div>
              <span class="text-sm font-bold text-on-surface min-w-[40px] text-right">{{ adminOverview.status_funnel[s] || 0 }}</span>
              <span class="text-xs text-outline min-w-[40px]">{{ statusPercent(adminOverview.status_funnel[s] || 0) }}%</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Empty state when no admin overview data -->
      <div v-if="!adminOverview" class="bg-surface-card rounded-xl shadow-[0_20px_40px_rgba(133,83,0,0.04)] p-8 text-center">
        <span class="material-symbols-outlined text-4xl text-outline-variant mb-2">analytics</span>
        <p class="text-sm text-outline">{{ t('dash.no_weekly_data') }}</p>
      </div>
    </div>
  </div>
</template>
