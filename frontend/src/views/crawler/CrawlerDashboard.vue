<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import client from '@/api/client'
import { useI18n } from '@/i18n'
import { ElMessage } from 'element-plus'

const { t, locale } = useI18n()

interface CrawlJob {
  id: string
  platform: string
  status: string
  params: Record<string, unknown>
  results_count: number
  error_message: string | null
  started_at: string | null
  completed_at: string | null
  created_at: string
}

const loading = ref(false)
const jobs = ref<CrawlJob[]>([])
const submitting = ref(false)
const activeFilter = ref('all')

const crawlForm = ref({
  platform: '',
  keyword: '',
  max_results: 50,
  region: '',
})

const platformOptions = [
  {
    label: 'Twitter / X',
    value: 'twitter',
    icon: 'tag',
    desc: 'XHunt, Kaito, Feedspot',
    color: 'bg-blue-100 text-blue-600',
  },
  {
    label: 'YouTube',
    value: 'youtube',
    icon: 'play_circle',
    desc: 'YouTube Data API v3',
    color: 'bg-red-100 text-red-600',
  },
  { label: 'Telegram', value: 'telegram', icon: 'send', desc: 'Telethon / MTProto', color: 'bg-sky-100 text-sky-600' },
  {
    label: 'Discord',
    value: 'discord',
    icon: 'forum',
    desc: 'Discord Bot API',
    color: 'bg-indigo-100 text-indigo-600',
  },
  {
    label: 'Instagram',
    value: 'instagram',
    icon: 'photo_camera',
    desc: 'Graph API',
    color: 'bg-pink-100 text-pink-600',
  },
  {
    label: 'TikTok',
    value: 'tiktok',
    icon: 'music_note',
    desc: 'TikTok Research API',
    color: 'bg-gray-100 text-gray-600',
  },
]

const sourceOptions = [
  { label: 'XHunt KOL Ranking', value: 'xhunt' },
  { label: 'Kaito Yaps Score', value: 'kaito' },
  { label: 'Feedspot List', value: 'feedspot' },
  { label: 'Custom Search', value: 'custom' },
]

const statusConfig: Record<string, { label: string; labelEn: string; bg: string }> = {
  pending: { label: 'Pending', labelEn: 'Pending', bg: 'bg-slate-100 text-slate-600' },
  running: { label: 'Running', labelEn: 'Running', bg: 'bg-blue-100 text-blue-700' },
  completed: { label: 'Completed', labelEn: 'Completed', bg: 'bg-emerald-100 text-emerald-700' },
  failed: { label: 'Failed', labelEn: 'Failed', bg: 'bg-red-100 text-red-700' },
  cancelled: { label: 'Cancelled', labelEn: 'Cancelled', bg: 'bg-amber-100 text-amber-700' },
}

const filteredJobs = computed(() => {
  if (activeFilter.value === 'all') return jobs.value
  return jobs.value.filter((j) => j.platform === activeFilter.value)
})

const platformStats = computed(() => {
  const stats: Record<string, { total: number; completed: number; running: number; kols: number }> = {}
  for (const j of jobs.value) {
    if (!stats[j.platform]) stats[j.platform] = { total: 0, completed: 0, running: 0, kols: 0 }
    stats[j.platform].total++
    if (j.status === 'completed') {
      stats[j.platform].completed++
      stats[j.platform].kols += j.results_count
    }
    if (j.status === 'running') stats[j.platform].running++
  }
  return stats
})

async function fetchJobs() {
  loading.value = true
  try {
    const { data } = await client.get('/crawler/jobs', { params: { page_size: 50 } })
    // Normalize field names: API returns query_params/finished_at, template uses params/completed_at
    const items = (data.items || data || []).map((j: any) => ({
      ...j,
      params: j.params || j.query_params || {},
      completed_at: j.completed_at || j.finished_at || null,
    }))
    jobs.value = items
  } catch {
    jobs.value = []
  } finally {
    loading.value = false
  }
}

async function triggerCrawl() {
  if (!crawlForm.value.platform) {
    ElMessage.warning(t('crawler.select_platform_warn'))
    return
  }
  submitting.value = true
  try {
    await client.post('/crawler/jobs', {
      platform: crawlForm.value.platform,
      query_params: {
        keyword: crawlForm.value.keyword,
        max_results: crawlForm.value.max_results,
        region: crawlForm.value.region,
      },
    })
    ElMessage.success(t('crawler.job_created'))
    crawlForm.value = { platform: '', keyword: '', max_results: 50, region: '' }
    await fetchJobs()
  } catch (err: any) {
    ElMessage.error(err.response?.data?.detail || t('crawler.job_failed'))
  } finally {
    submitting.value = false
  }
}

function fmtTime(ts: string | null): string {
  if (!ts) return '-'
  return new Date(ts).toLocaleString(locale.value === 'zh' ? 'zh-CN' : 'en-US', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}

function duration(start: string | null, end: string | null): string {
  if (!start) return '-'
  const s = new Date(start).getTime()
  const e = end ? new Date(end).getTime() : Date.now()
  const secs = Math.round((e - s) / 1000)
  if (secs < 60) return `${secs}s`
  return `${Math.floor(secs / 60)}m ${secs % 60}s`
}

onMounted(() => fetchJobs())
</script>

<template>
  <div class="font-body">
    <!-- Header -->
    <div class="flex items-end justify-between mb-6">
      <div>
        <h1 class="font-headline text-3xl font-extrabold text-on-surface tracking-tight">{{ t('crawler.title') }}</h1>
        <p class="mt-1 text-sm text-on-surface-variant">{{ t('crawler.subtitle') }}</p>
      </div>
      <button
        class="flex items-center gap-1.5 px-4 py-2 rounded-xl bg-surface-low text-sm text-on-surface-variant font-medium hover:bg-surface-high transition cursor-pointer"
        @click="fetchJobs"
      >
        <span class="material-symbols-outlined text-lg">refresh</span>
        {{ t('crawler.refresh') }}
      </button>
    </div>

    <!-- Platform cards -->
    <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3 mb-6">
      <div
        v-for="p in platformOptions"
        :key="p.value"
        :class="[
          'rounded-xl p-4 transition cursor-pointer',
          activeFilter === p.value
            ? 'bg-primary text-white shadow-lg shadow-primary/20'
            : 'bg-surface-card shadow-[0_20px_40px_rgba(77,65,223,0.04)] hover:shadow-[0_20px_40px_rgba(77,65,223,0.08)]',
        ]"
        @click="activeFilter = activeFilter === p.value ? 'all' : p.value"
      >
        <div class="flex items-center gap-2 mb-2">
          <span
            :class="[
              'material-symbols-outlined text-xl',
              activeFilter === p.value ? 'text-white' : p.color.split(' ')[1],
            ]"
            >{{ p.icon }}</span
          >
          <span class="text-sm font-semibold">{{ p.label }}</span>
        </div>
        <div
          :class="['text-[10px] uppercase tracking-wider', activeFilter === p.value ? 'text-white/70' : 'text-outline']"
        >
          {{ platformStats[p.value]?.kols || 0 }} KOLs · {{ platformStats[p.value]?.total || 0 }} jobs
        </div>
      </div>
    </div>

    <!-- Create Job -->
    <div class="bg-surface-card rounded-xl p-5 shadow-[0_20px_40px_rgba(77,65,223,0.04)] mb-6">
      <h2 class="font-headline font-bold text-on-surface mb-4">{{ t('crawler.create_job') }}</h2>
      <div class="flex items-end gap-3 flex-wrap">
        <div class="flex-1 min-w-[150px]">
          <label class="text-xs text-outline uppercase tracking-wider font-medium mb-1 block">
            {{ t('crawler.platform') }}
          </label>
          <select
            v-model="crawlForm.platform"
            class="w-full px-3 py-2.5 rounded-lg bg-surface-low text-sm text-on-surface border-none focus:outline-none focus:ring-2 focus:ring-primary/20"
          >
            <option value="">{{ t('crawler.select_platform') }}</option>
            <option v-for="p in platformOptions" :key="p.value" :value="p.value">{{ p.label }}</option>
          </select>
        </div>
        <div class="flex-[2] min-w-[200px]">
          <label class="text-xs text-outline uppercase tracking-wider font-medium mb-1 block">
            {{ t('crawler.keyword_source') }}
          </label>
          <input
            v-model="crawlForm.keyword"
            type="text"
            placeholder="e.g. DeFi KOL, xhunt top 100"
            class="w-full px-3 py-2.5 rounded-lg bg-surface-low text-sm text-on-surface placeholder:text-outline border-none focus:outline-none focus:ring-2 focus:ring-primary/20"
          />
        </div>
        <div class="w-[100px]">
          <label class="text-xs text-outline uppercase tracking-wider font-medium mb-1 block">
            {{ t('crawler.limit') }}
          </label>
          <input
            v-model.number="crawlForm.max_results"
            type="number"
            min="10"
            max="500"
            class="w-full px-3 py-2.5 rounded-lg bg-surface-low text-sm text-on-surface border-none focus:outline-none focus:ring-2 focus:ring-primary/20"
          />
        </div>
        <div class="w-[100px]">
          <label class="text-xs text-outline uppercase tracking-wider font-medium mb-1 block">
            {{ t('crawler.region') }}
          </label>
          <input
            v-model="crawlForm.region"
            type="text"
            placeholder="APAC"
            class="w-full px-3 py-2.5 rounded-lg bg-surface-low text-sm text-on-surface placeholder:text-outline border-none focus:outline-none focus:ring-2 focus:ring-primary/20"
          />
        </div>
        <button
          :disabled="submitting || !crawlForm.platform"
          class="flex items-center gap-1.5 px-5 py-2.5 rounded-lg bg-gradient-to-r from-primary to-primary-container text-white text-sm font-semibold shadow-lg shadow-primary/20 hover:shadow-xl transition cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed"
          @click="triggerCrawl"
        >
          <span class="material-symbols-outlined text-lg">rocket_launch</span>
          {{ t('crawler.launch') }}
        </button>
      </div>
    </div>

    <!-- Job List -->
    <div class="bg-surface-card rounded-xl shadow-[0_20px_40px_rgba(77,65,223,0.04)] overflow-hidden">
      <div class="flex items-center justify-between px-6 py-4">
        <h2 class="font-headline font-bold text-on-surface">
          {{ t('crawler.job_history') }}
          <span v-if="activeFilter !== 'all'" class="text-primary text-sm font-normal ml-2">
            ({{ activeFilter }})
          </span>
        </h2>
        <span class="text-xs text-outline">{{ filteredJobs.length }} {{ t('crawler.jobs') }}</span>
      </div>

      <div class="overflow-x-auto">
        <table class="w-full">
          <thead>
            <tr class="text-left">
              <th class="px-6 py-3 text-[10px] font-semibold uppercase tracking-wider text-outline">
                {{ t('crawler.col_platform') }}
              </th>
              <th class="px-4 py-3 text-[10px] font-semibold uppercase tracking-wider text-outline">
                {{ t('crawler.col_status') }}
              </th>
              <th class="px-4 py-3 text-[10px] font-semibold uppercase tracking-wider text-outline">
                {{ t('crawler.col_params') }}
              </th>
              <th class="px-4 py-3 text-[10px] font-semibold uppercase tracking-wider text-outline">
                {{ t('crawler.col_results') }}
              </th>
              <th class="px-4 py-3 text-[10px] font-semibold uppercase tracking-wider text-outline">
                {{ t('crawler.col_duration') }}
              </th>
              <th class="px-4 py-3 text-[10px] font-semibold uppercase tracking-wider text-outline">
                {{ t('crawler.col_time') }}
              </th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="job in filteredJobs"
              :key="job.id"
              :class="['hover:bg-surface-low transition', { 'opacity-50': job.status === 'cancelled' }]"
            >
              <td class="px-6 py-3.5">
                <div class="flex items-center gap-2">
                  <span
                    :class="[
                      'material-symbols-outlined text-lg',
                      platformOptions.find((p) => p.value === job.platform)?.color.split(' ')[1] || 'text-outline',
                    ]"
                  >
                    {{ platformOptions.find((p) => p.value === job.platform)?.icon || 'public' }}
                  </span>
                  <span class="text-sm font-medium text-on-surface capitalize">{{ job.platform }}</span>
                </div>
              </td>
              <td class="px-4 py-3.5">
                <span
                  :class="[
                    'text-xs font-medium px-2.5 py-1 rounded-full',
                    statusConfig[job.status]?.bg || 'bg-slate-100 text-slate-600',
                  ]"
                >
                  {{ statusConfig[job.status]?.labelEn || job.status }}
                </span>
                <span
                  v-if="job.status === 'running'"
                  class="inline-block w-1.5 h-1.5 rounded-full bg-blue-500 animate-pulse ml-1"
                ></span>
              </td>
              <td class="px-4 py-3.5">
                <div class="text-xs text-on-surface-variant max-w-[250px]">
                  <span v-if="job.params.source" class="font-medium text-primary">{{ job.params.source }}</span>
                  <span v-if="job.params.keyword"> · {{ job.params.keyword }}</span>
                  <span v-if="job.params.max_results"> · max:{{ job.params.max_results }}</span>
                  <span v-if="job.params.min_members"> · min:{{ job.params.min_members }}</span>
                  <span v-if="job.params.region"> · {{ job.params.region }}</span>
                </div>
              </td>
              <td class="px-4 py-3.5">
                <span v-if="job.results_count > 0" class="text-sm font-bold text-on-surface">{{
                  job.results_count
                }}</span>
                <span v-else class="text-sm text-outline">-</span>
                <span v-if="job.error_message" class="block text-[10px] text-error mt-0.5 truncate max-w-[150px]">{{
                  job.error_message
                }}</span>
              </td>
              <td class="px-4 py-3.5 text-xs text-on-surface-variant">
                {{ duration(job.started_at, job.completed_at) }}
              </td>
              <td class="px-4 py-3.5 text-xs text-outline">
                {{ fmtTime(job.started_at || job.created_at) }}
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-if="filteredJobs.length === 0 && !loading" class="px-6 py-12 text-center">
        <span class="material-symbols-outlined text-3xl text-outline-variant">search_off</span>
        <p class="text-sm text-outline mt-2">{{ t('crawler.no_jobs') }}</p>
      </div>
    </div>
  </div>
</template>
