<script setup lang="ts">
import { ref, computed, onMounted, watch, nextTick, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useI18n } from '@/i18n'
import client from '@/api/client'
import * as echarts from 'echarts/core'
import { MapChart, EffectScatterChart } from 'echarts/charts'
import { TooltipComponent, GeoComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'

echarts.use([MapChart, EffectScatterChart, TooltipComponent, GeoComponent, CanvasRenderer])

const router = useRouter()
const authStore = useAuthStore()
const { t } = useI18n()
const isAdmin = computed(() => authStore.isAdmin)

const adminOverview = ref<any>(null)
const overviewPeriod = ref('week')

const periodOptions = [
  { key: 'week', labelKey: 'dash.period_week' },
  { key: 'last_week', labelKey: 'dash.period_last_week' },
  { key: 'month', labelKey: 'dash.period_month' },
  { key: 'quarter', labelKey: 'dash.period_quarter' },
  { key: 'all', labelKey: 'dash.period_all' },
]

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

function statusLabel(key: string): string {
  return t('status.short.' + key)
}

const totalStatusCount = computed(() => {
  if (!adminOverview.value?.status_funnel) return 0
  return Object.values(adminOverview.value.status_funnel as Record<string, number>).reduce((a: number, b: number) => a + b, 0)
})

function statusPercent(count: number): number {
  if (!totalStatusCount.value) return 0
  return Math.round((count / totalStatusCount.value) * 100)
}

// Map
const regionCoords: Record<string, [number, number]> = {
  CN: [104, 35], OC: [134, -25], JP: [139, 36], SA: [78, 22],
  IDN: [118, -2], VN: [108, 16], CIS: [68, 55], TR: [35, 39],
  PK: [70, 30], AF: [25, 0], ZA: [25, -30], FR: [2, 47],
  DE: [10, 51], EU: [15, 50], US: [-98, 39], AR: [-64, -34],
  BR: [-51, -14], Other: [0, 0],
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

  if (mapChart) mapChart.dispose()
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
        return `<strong>${d.name}</strong><br/>KOL: <strong>${d.total}</strong><br/>${t('dash.col_new_kols')}: ${d.newKols}<br/>${t('dash.col_whitelisted')}: ${d.whitelisted}<br/>${t('dash.col_followups')}: ${d.followups}`
      },
    },
    geo: {
      map: 'world', roam: false, silent: true,
      itemStyle: { areaColor: '#f5f5f4', borderColor: '#d6d3d1', borderWidth: 0.5 },
      emphasis: { disabled: true },
      top: 20, bottom: 20, left: 20, right: 20,
    },
    series: [{
      type: 'effectScatter',
      coordinateSystem: 'geo',
      data: scatterData,
      symbolSize: (val: number[]) => Math.max(8, Math.min(40, (val[2] / maxVal) * 40)),
      showEffectOn: 'render',
      rippleEffect: { brushType: 'stroke', scale: 3, period: 4 },
      itemStyle: { color: '#855300', shadowBlur: 10, shadowColor: 'rgba(133,83,0,0.3)' },
      label: {
        show: true, position: 'top',
        formatter: (params: any) => params.data.name.split(' — ')[0],
        fontSize: 10, fontWeight: 'bold', color: '#855300',
      },
    }],
  })
}

watch(adminOverview, () => {
  if (adminOverview.value) nextTick(() => initMap())
})

onMounted(() => {
  fetchAdminOverview()
})

onUnmounted(() => {
  if (mapChart) { mapChart.dispose(); mapChart = null }
})
</script>

<template>
  <div class="font-body">
    <!-- Header -->
    <div class="mb-6">
      <p class="text-[10px] uppercase tracking-widest font-bold text-on-surface-variant mb-2">
        {{ t('nav.region_board') }}
      </p>
      <h1 class="font-headline text-3xl md:text-4xl font-extrabold text-on-surface tracking-tight">
        {{ t('dash.region_map') }}
      </h1>
    </div>

    <!-- Period Selector -->
    <div class="flex items-center gap-2 mb-6 flex-wrap">
      <button
        v-for="p in periodOptions"
        :key="p.key"
        :class="[
          'px-4 py-2 rounded-full text-sm font-medium transition cursor-pointer',
          overviewPeriod === p.key
            ? 'bg-primary text-white shadow-md shadow-primary/20'
            : 'bg-surface-low text-on-surface-variant hover:bg-surface-high',
        ]"
        @click="setOverviewPeriod(p.key)"
      >
        {{ t(p.labelKey) }}
      </button>
    </div>

    <!-- World Map (admin only) -->
    <div v-if="isAdmin && adminOverview" class="mb-6">
      <div class="bg-surface-card rounded-xl shadow-[0_20px_40px_rgba(133,83,0,0.04)] overflow-hidden">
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
              <tr v-for="row in (adminOverview.region_stats || [])" :key="row.region_code" class="hover:bg-surface-low transition">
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
              <tr v-for="(bd, idx) in adminOverview.bd_leaderboard" :key="bd.name" class="hover:bg-surface-low transition">
                <td class="px-6 py-3">
                  <span
                    :class="[
                      'inline-flex items-center justify-center w-6 h-6 rounded-full text-xs font-bold',
                      idx === 0 ? 'bg-amber-100 text-amber-800' : idx === 1 ? 'bg-stone-100 text-stone-600' : idx === 2 ? 'bg-orange-100 text-orange-700' : 'text-outline',
                    ]"
                  >{{ idx + 1 }}</span>
                </td>
                <td class="px-4 py-3"><span class="text-sm font-medium text-on-surface">{{ bd.name }}</span></td>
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
            <span :class="['inline-block text-xs font-medium px-2.5 py-0.5 rounded-full min-w-[72px] text-center', statusColor[s]]">
              {{ statusLabel(s) }}
            </span>
            <div class="flex-1 h-5 bg-surface-low rounded-full overflow-hidden">
              <div
                :class="['h-full rounded-full transition-all duration-500', s === 'whitelisted' ? 'bg-emerald-400' : s === 'rejected' ? 'bg-red-300' : 'bg-primary/60']"
                :style="{ width: statusPercent(adminOverview.status_funnel[s] || 0) + '%' }"
              ></div>
            </div>
            <span class="text-sm font-bold text-on-surface min-w-[40px] text-right">{{ adminOverview.status_funnel[s] || 0 }}</span>
            <span class="text-xs text-outline min-w-[40px]">{{ statusPercent(adminOverview.status_funnel[s] || 0) }}%</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Loading -->
    <div v-if="!adminOverview" class="bg-surface-card rounded-xl shadow-[0_20px_40px_rgba(133,83,0,0.04)] p-8 text-center">
      <span class="material-symbols-outlined text-4xl text-outline-variant mb-2">analytics</span>
      <p class="text-sm text-outline">{{ t('dash.no_weekly_data') }}</p>
    </div>
  </div>
</template>
