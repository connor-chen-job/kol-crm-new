<script setup lang="ts">
import { onMounted, ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useKOLStore } from '@/stores/kol'
import { useAuthStore } from '@/stores/auth'
import { UserRole } from '@/types/user'
import StatusBadge from '@/components/StatusBadge.vue'
import { useI18n } from '@/i18n'
import { updateCollaborationStatus, getCollaborations } from '@/api/collaboration'
import type { Collaboration } from '@/types/collaboration'

const { t, locale } = useI18n()
const route = useRoute()
const router = useRouter()
const kolStore = useKOLStore()
const authStore = useAuthStore()
const loading = ref(false)
const activeTab = ref('overview')

const kolId = route.params.id as string
const kol = computed(() => kolStore.currentKOL)
const role = computed(() => authStore.user?.role)
const canEdit = computed(() => true)

const primaryPlatform = computed(() => {
  if (!kol.value?.platforms?.length) return null
  return kol.value.platforms.find((p) => p.platform === 'twitter') || kol.value.platforms[0]
})

// Follow-up
const followUpStatus = ref(kol.value?.latest_collab_status || 'contacted')
const followUpNote = ref('')
const followUpHistory = ref<{ status: string; note: string; time: string; user: string }[]>([])
const latestCollab = ref<Collaboration | null>(null)
const statusChanging = ref(false)

const statusOptions = computed(() => [
  { label: t('status.yet_assigned_bd'), value: 'yet_assigned_bd', color: 'bg-stone-100 text-stone-600' },
  { label: t('status.assigned_bd'), value: 'assigned_bd', color: 'bg-amber-100 text-amber-800' },
  { label: t('status.contacted'), value: 'contacted', color: 'bg-amber-100 text-amber-800' },
  { label: t('status.responded'), value: 'responded', color: 'bg-primary-fixed text-amber-900' },
  { label: t('status.confirmed'), value: 'confirmed', color: 'bg-secondary-fixed/30 text-secondary' },
  { label: t('status.whitelisted'), value: 'whitelisted', color: 'bg-emerald-100 text-emerald-800' },
  { label: t('status.rejected'), value: 'rejected', color: 'bg-red-100 text-red-800' },
])

function statusLabel(val: string) {
  return statusOptions.value.find((o) => o.value === val)?.label || val
}
function statusColor(val: string) {
  return statusOptions.value.find((o) => o.value === val)?.color || 'bg-slate-100 text-slate-600'
}

function addFollowUp() {
  if (!followUpNote.value.trim()) return
  const d = new Date()
  const pad = (n: number) => String(n).padStart(2, '0')
  followUpHistory.value.unshift({
    status: kol.value?.latest_collab_status || '',
    note: followUpNote.value,
    time: `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`,
    user: authStore.user?.full_name || '-',
  })
  followUpNote.value = ''
}

async function handleStatusChange(newStatus: string) {
  if (!latestCollab.value) return
  statusChanging.value = true
  try {
    await updateCollaborationStatus(latestCollab.value.id, newStatus)
    followUpStatus.value = newStatus
    // Refresh KOL to update latest_collab_status
    await kolStore.fetchKOL(kolId)
    // Refresh collaboration
    const { data } = await getCollaborations(1, 1, undefined, undefined, kolId)
    if (data.items.length) {
      latestCollab.value = data.items[0]
    }
  } catch {
    // error handled by interceptor
  } finally {
    statusChanging.value = false
  }
}

onMounted(async () => {
  loading.value = true
  try {
    await kolStore.fetchKOL(kolId)
    if (kol.value?.latest_collab_status) {
      followUpStatus.value = kol.value.latest_collab_status
    }
    // Fetch latest collaboration for this KOL
    const { data } = await getCollaborations(1, 1, undefined, undefined, kolId)
    if (data.items.length) {
      latestCollab.value = data.items[0]
      followUpStatus.value = latestCollab.value.status
    }
  } finally {
    loading.value = false
  }
})

function fmt(num: number | null | undefined): string {
  if (num == null) return '-'
  if (num >= 1_000_000) return (num / 1_000_000).toFixed(1) + 'M'
  if (num >= 1_000) return (num / 1_000).toFixed(1) + 'K'
  return String(num)
}

function fmtDate(d: string | null | undefined): string {
  if (!d) return '-'
  return new Date(d).toLocaleDateString('en-US', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })
}

// Content — fetched from API, empty by default
const recentPosts = ref<{ text: string; views: number; likes: number; retweets: number; time: string }[]>([])

// Campaign posts with tweet metrics
interface CampaignPost {
  name: string
  url: string
  added_at: string
  added_by: string
  metrics?: {
    views: number
    likes: number
    retweets: number
    replies: number
    quotes: number
    bookmarks: number
  }
  loading?: boolean
}

const campaignPosts = ref<CampaignPost[]>([])
const newCampaignName = ref('')
const newCampaignUrl = ref('')

function extractTweetId(url: string): string | null {
  const match = url.match(/(?:twitter\.com|x\.com)\/\w+\/status\/(\d+)/)
  return match ? match[1] : null
}

async function fetchTweetMetrics(tweetId: string) {
  try {
    const resp = await fetch(`https://api.tweetapi.com/tw-v2/tweet/details?tweetId=${tweetId}`, {
      headers: { 'X-API-Key': 'sk_c2a47559a73cc301c13fd48c977113ea05e35074' },
    })
    if (!resp.ok) return null
    const data = await resp.json()
    const tweet = data?.data?.tweet
    if (!tweet) return null
    return {
      views: tweet.viewCount || 0,
      likes: tweet.likeCount || 0,
      retweets: tweet.retweetCount || 0,
      replies: tweet.replyCount || 0,
      quotes: tweet.quoteCount || 0,
      bookmarks: tweet.bookmarkCount || 0,
    }
  } catch {
    return null
  }
}

async function addCampaignPost() {
  if (!newCampaignName.value.trim() || !newCampaignUrl.value.trim()) return
  const url = newCampaignUrl.value.trim()
  const post: CampaignPost = {
    name: newCampaignName.value.trim(),
    url,
    added_at: new Date().toLocaleString('zh-CN'),
    added_by: authStore.user?.full_name || '-',
    loading: true,
  }
  campaignPosts.value.unshift(post)
  newCampaignName.value = ''
  newCampaignUrl.value = ''

  // Auto-fetch tweet metrics if it's a Twitter/X URL
  const tweetId = extractTweetId(url)
  if (tweetId) {
    const metrics = await fetchTweetMetrics(tweetId)
    if (metrics) post.metrics = metrics
  }
  post.loading = false
}

async function refreshMetrics(post: CampaignPost) {
  const tweetId = extractTweetId(post.url)
  if (!tweetId) return
  post.loading = true
  const metrics = await fetchTweetMetrics(tweetId)
  if (metrics) post.metrics = metrics
  post.loading = false
}

function removeCampaignPost(idx: number) {
  campaignPosts.value.splice(idx, 1)
}

const tabs = computed(() => [
  { key: 'overview', label: t('detail.tab_overview'), icon: 'dashboard' },
  { key: 'content', label: t('detail.tab_content'), icon: 'article' },
  { key: 'campaigns', label: t('detail.tab_campaigns'), icon: 'link' },
  { key: 'followup', label: t('detail.tab_followup'), icon: 'task_alt' },
  { key: 'notes', label: t('detail.tab_notes'), icon: 'edit_note' },
])
</script>

<template>
  <div class="font-body">
    <template v-if="kol">
      <!-- Top Bar -->
      <div class="flex items-center justify-between mb-6">
        <button
          class="flex items-center gap-1 text-sm text-on-surface-variant hover:text-primary transition cursor-pointer min-h-[44px]"
          @click="router.push('/kols')"
        >
          <span class="material-symbols-outlined text-lg">arrow_back</span>
          {{ t('detail.back') }}
        </button>
        <button
          v-if="canEdit"
          class="flex items-center gap-2 px-4 py-2 rounded-full bg-surface-low text-sm text-on-surface-variant font-medium hover:bg-surface-high transition cursor-pointer min-h-[44px]"
          @click="router.push(`/kols/${kolId}/edit`)"
        >
          <span class="material-symbols-outlined text-lg">edit</span>
          {{ t('detail.edit_btn') }}
        </button>
      </div>

      <!-- Profile Header -->
      <div class="bg-surface-card rounded-2xl shadow-[0_20px_40px_rgba(77,65,223,0.04)] p-4 md:p-6 mb-6">
        <div class="flex items-start gap-3 md:gap-5">
          <!-- Avatar -->
          <div class="w-12 h-12 md:w-16 md:h-16 rounded-2xl bg-primary-fixed flex items-center justify-center shrink-0">
            <span class="text-primary font-bold text-xl md:text-2xl">{{ kol.name[0] }}</span>
          </div>
          <!-- Info -->
          <div class="flex-1 min-w-0">
            <div class="flex items-center gap-3 mb-1">
              <h1 class="font-headline text-2xl font-extrabold text-on-surface tracking-tight">{{ kol.name }}</h1>
              <StatusBadge v-if="kol.latest_collab_status" :status="kol.latest_collab_status" />
              <span
                v-else-if="primaryPlatform"
                :class="['px-2.5 py-0.5 rounded-full text-xs font-medium', statusColor(followUpStatus)]"
              >
                {{ statusLabel(followUpStatus) }}
              </span>
            </div>
            <div v-if="primaryPlatform" class="flex items-center gap-2 mb-3">
              <a :href="primaryPlatform.url || '#'" target="_blank" class="text-sm text-primary hover:underline"
                >@{{ primaryPlatform.handle }}</a
              >
              <span class="text-xs text-outline">·</span>
              <span class="text-xs text-outline">{{ kol.region_id || 'Unknown' }}</span>
              <span class="text-xs text-outline">·</span>
              <span class="text-xs text-outline">{{ kol.source }}</span>
            </div>
            <!-- Tags -->
            <div class="flex gap-1.5 flex-wrap">
              <span
                v-for="tag in kol.tags"
                :key="tag"
                class="px-2.5 py-0.5 rounded-full bg-primary-fixed/60 text-primary text-xs font-medium"
                >{{ tag }}</span
              >
            </div>
          </div>
          <!-- Key Stats -->
          <div class="hidden lg:flex items-center gap-6 shrink-0">
            <div class="text-center">
              <div class="text-2xl font-extrabold font-headline text-on-surface">
                {{ fmt(primaryPlatform?.followers) }}
              </div>
              <div class="text-[10px] text-outline uppercase tracking-wider font-medium mt-0.5">
                {{ t('detail.followers') }}
              </div>
            </div>
            <div class="w-px h-10 bg-outline-variant/30"></div>
            <div class="text-center">
              <div class="text-2xl font-extrabold font-headline text-primary">
                {{ primaryPlatform?.engagement_rate || '-' }}%
              </div>
              <div class="text-[10px] text-outline uppercase tracking-wider font-medium mt-0.5">
                {{ t('detail.engagement') }}
              </div>
            </div>
            <div class="w-px h-10 bg-outline-variant/30"></div>
            <div class="text-center">
              <div class="text-2xl font-extrabold font-headline text-on-surface">
                {{ fmt(primaryPlatform?.avg_views_7d) }}
              </div>
              <div class="text-[10px] text-outline uppercase tracking-wider font-medium mt-0.5">
                {{ t('detail.7d_avg_views') }}
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Tabs -->
      <div
        class="flex items-center gap-1 mb-6 border-b border-outline-variant/20 pb-px overflow-x-auto scrollbar-hide -mx-4 px-4 md:mx-0 md:px-0"
      >
        <button
          v-for="tab in tabs"
          :key="tab.key"
          :class="[
            'flex items-center gap-1.5 px-3 md:px-4 py-2.5 text-sm font-medium transition cursor-pointer whitespace-nowrap -mb-px min-h-[44px]',
            activeTab === tab.key
              ? 'text-primary border-b-2 border-primary'
              : 'text-on-surface-variant hover:text-on-surface',
          ]"
          @click="activeTab = tab.key"
        >
          <span class="material-symbols-outlined text-lg">{{ tab.icon }}</span>
          {{ tab.label }}
        </button>
      </div>

      <!-- Tab: Overview -->
      <div v-if="activeTab === 'overview'" class="space-y-6">
        <!-- Platform Cards -->
        <div class="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-3 md:gap-4">
          <div
            v-for="plat in kol.platforms"
            :key="plat.id"
            class="bg-surface-card rounded-xl p-5 shadow-[0_20px_40px_rgba(77,65,223,0.04)]"
          >
            <div class="flex items-center justify-between mb-4">
              <div class="flex items-center gap-2">
                <span class="material-symbols-outlined text-lg text-primary">
                  {{
                    plat.platform === 'twitter'
                      ? 'tag'
                      : plat.platform === 'youtube'
                        ? 'play_circle'
                        : plat.platform === 'telegram'
                          ? 'send'
                          : 'public'
                  }}
                </span>
                <span class="text-sm font-semibold text-on-surface capitalize">{{ plat.platform }}</span>
              </div>
              <a v-if="plat.url" :href="plat.url" target="_blank" class="text-xs text-primary hover:underline"
                >@{{ plat.handle }}</a
              >
            </div>
            <div class="grid grid-cols-2 gap-3">
              <div class="bg-surface-low rounded-lg p-3">
                <div class="text-[10px] text-outline uppercase tracking-wider font-medium">
                  {{ t('detail.followers') }}
                </div>
                <div class="text-lg font-bold font-headline text-on-surface mt-0.5">{{ fmt(plat.followers) }}</div>
              </div>
              <div class="bg-surface-low rounded-lg p-3">
                <div class="text-[10px] text-outline uppercase tracking-wider font-medium">
                  {{ t('detail.engagement') }}
                </div>
                <div class="text-lg font-bold font-headline text-primary mt-0.5">
                  {{ plat.engagement_rate || '-' }}%
                </div>
              </div>
              <div class="bg-surface-low rounded-lg p-3">
                <div class="text-[10px] text-outline uppercase tracking-wider font-medium">
                  {{ t('detail.7d_views') }}
                </div>
                <div class="text-lg font-bold font-headline text-on-surface mt-0.5">{{ fmt(plat.avg_views_7d) }}</div>
              </div>
              <div class="bg-surface-low rounded-lg p-3">
                <div class="text-[10px] text-outline uppercase tracking-wider font-medium">
                  {{ t('detail.7d_likes') }}
                </div>
                <div class="text-lg font-bold font-headline text-on-surface mt-0.5">{{ fmt(plat.avg_likes_7d) }}</div>
              </div>
              <div class="bg-surface-low rounded-lg p-3">
                <div class="text-[10px] text-outline uppercase tracking-wider font-medium">
                  {{ t('detail.7d_retweets') }}
                </div>
                <div class="text-lg font-bold font-headline text-on-surface mt-0.5">
                  {{ fmt(plat.avg_retweets_7d) }}
                </div>
              </div>
              <div class="bg-surface-low rounded-lg p-3">
                <div class="text-[10px] text-outline uppercase tracking-wider font-medium">
                  {{ t('detail.last_post') }}
                </div>
                <div class="text-sm font-medium text-on-surface mt-0.5">{{ fmtDate(plat.last_post_time) }}</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Tab: Content -->
      <div v-if="activeTab === 'content'" class="space-y-4">
        <!-- Campaign posts with metrics -->
        <div
          v-if="campaignPosts.filter((p) => p.metrics).length"
          class="bg-surface-card rounded-xl shadow-[0_20px_40px_rgba(77,65,223,0.04)] overflow-hidden"
        >
          <div class="px-6 py-4">
            <h3 class="font-headline font-bold text-on-surface">{{ t('detail.recent_content') }}</h3>
          </div>
          <div
            v-for="(post, idx) in campaignPosts.filter((p) => p.metrics)"
            :key="idx"
            :class="['px-6 py-4', { 'border-t border-outline-variant/20': idx > 0 }]"
          >
            <div class="flex items-center gap-3 mb-2">
              <span class="material-symbols-outlined text-lg text-primary">campaign</span>
              <span class="text-sm font-semibold text-on-surface">{{ post.name }}</span>
              <a :href="post.url" target="_blank" class="text-xs text-primary hover:underline ml-auto"
                >{{ t('detail.view_tweet') }} &rarr;</a
              >
            </div>
            <div v-if="post.metrics" class="grid grid-cols-3 md:grid-cols-6 gap-2 mt-2">
              <div class="bg-surface-low rounded-lg px-3 py-2 text-center">
                <div class="text-lg font-bold text-on-surface">{{ fmt(post.metrics.views) }}</div>
                <div class="text-[10px] text-outline uppercase">{{ t('detail.views') }}</div>
              </div>
              <div class="bg-surface-low rounded-lg px-3 py-2 text-center">
                <div class="text-lg font-bold text-red-500">{{ fmt(post.metrics.likes) }}</div>
                <div class="text-[10px] text-outline uppercase">{{ t('detail.likes') }}</div>
              </div>
              <div class="bg-surface-low rounded-lg px-3 py-2 text-center">
                <div class="text-lg font-bold text-emerald-600">{{ fmt(post.metrics.retweets) }}</div>
                <div class="text-[10px] text-outline uppercase">{{ t('detail.retweets') }}</div>
              </div>
              <div class="bg-surface-low rounded-lg px-3 py-2 text-center">
                <div class="text-lg font-bold text-blue-600">{{ fmt(post.metrics.replies) }}</div>
                <div class="text-[10px] text-outline uppercase">{{ t('detail.replies') }}</div>
              </div>
              <div class="bg-surface-low rounded-lg px-3 py-2 text-center">
                <div class="text-lg font-bold text-on-surface-variant">{{ fmt(post.metrics.quotes) }}</div>
                <div class="text-[10px] text-outline uppercase">{{ t('detail.quotes') }}</div>
              </div>
              <div class="bg-surface-low rounded-lg px-3 py-2 text-center">
                <div class="text-lg font-bold text-on-surface-variant">{{ fmt(post.metrics.bookmarks) }}</div>
                <div class="text-[10px] text-outline uppercase">{{ t('detail.bookmarks') }}</div>
              </div>
            </div>
          </div>
        </div>

        <!-- Empty state -->
        <div v-else class="bg-surface-card rounded-xl shadow-[0_20px_40px_rgba(77,65,223,0.04)] overflow-hidden">
          <div class="px-6 py-12 text-center">
            <span class="material-symbols-outlined text-4xl text-outline-variant">article</span>
            <p class="text-sm text-outline mt-2">
              {{ t('detail.no_content') }}
            </p>
          </div>
        </div>
      </div>

      <!-- Tab: Campaign Posts -->
      <div v-if="activeTab === 'campaigns'" class="space-y-4">
        <!-- Add form (only for users with edit permission) -->
        <div v-if="canEdit" class="bg-surface-card rounded-xl p-5 shadow-[0_20px_40px_rgba(77,65,223,0.04)]">
          <h3 class="font-headline font-bold text-on-surface mb-4">{{ t('detail.campaign_add') }}</h3>
          <div class="flex flex-col md:flex-row items-stretch md:items-center gap-3">
            <input
              v-model="newCampaignName"
              type="text"
              :placeholder="'Campaign name (e.g. Q2 DeFi Push)'"
              class="flex-1 px-3 py-2.5 rounded-lg bg-surface-low text-sm text-on-surface placeholder:text-outline border-none focus:outline-none focus:ring-2 focus:ring-primary/20 min-h-[44px]"
            />
            <input
              v-model="newCampaignUrl"
              type="text"
              :placeholder="'Post URL (https://x.com/...)'"
              class="flex-1 md:flex-[2] px-3 py-2.5 rounded-lg bg-surface-low text-sm text-on-surface placeholder:text-outline border-none focus:outline-none focus:ring-2 focus:ring-primary/20 min-h-[44px]"
              @keyup.enter="addCampaignPost"
            />
            <button
              :disabled="!newCampaignName.trim() || !newCampaignUrl.trim()"
              class="flex items-center justify-center gap-1.5 px-4 py-2.5 rounded-lg bg-primary text-white text-sm font-medium hover:bg-primary-container transition cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed min-h-[44px]"
              @click="addCampaignPost"
            >
              <span class="material-symbols-outlined text-lg">add_link</span>
              {{ t('detail.campaign_add_btn') }}
            </button>
          </div>
        </div>

        <!-- List -->
        <div class="bg-surface-card rounded-xl shadow-[0_20px_40px_rgba(77,65,223,0.04)] overflow-hidden">
          <div class="px-6 py-4 flex items-center justify-between">
            <h3 class="font-headline font-bold text-on-surface">{{ t('detail.campaign_records') }}</h3>
            <span class="text-xs text-outline">{{
              t('detail.campaign_records_count', { n: campaignPosts.length })
            }}</span>
          </div>

          <div v-if="campaignPosts.length">
            <div
              v-for="(post, idx) in campaignPosts"
              :key="idx"
              :class="[
                'px-6 py-4 hover:bg-surface-low transition group',
                { 'border-t border-outline-variant/20': idx > 0 },
              ]"
            >
              <div class="flex items-center gap-4">
                <!-- Icon -->
                <div class="w-9 h-9 rounded-lg bg-primary-fixed flex items-center justify-center shrink-0">
                  <span class="material-symbols-outlined text-primary text-lg">campaign</span>
                </div>

                <!-- Info -->
                <div class="flex-1 min-w-0">
                  <div class="text-sm font-semibold text-on-surface">{{ post.name }}</div>
                  <a
                    :href="post.url"
                    target="_blank"
                    class="text-xs text-primary hover:underline truncate block mt-0.5"
                  >
                    {{ post.url }}
                  </a>
                </div>

                <!-- Meta -->
                <div class="text-right shrink-0">
                  <div class="text-xs text-outline">{{ post.added_by }}</div>
                  <div class="text-xs text-outline-variant mt-0.5">{{ post.added_at }}</div>
                </div>

                <!-- Refresh button -->
                <button
                  v-if="canEdit && extractTweetId(post.url)"
                  class="p-1.5 rounded-lg hover:bg-surface-low transition cursor-pointer opacity-0 group-hover:opacity-100"
                  title="Refresh metrics"
                  @click="refreshMetrics(post)"
                >
                  <span class="material-symbols-outlined text-lg text-primary" :class="{ 'animate-spin': post.loading }"
                    >refresh</span
                  >
                </button>
              </div>

              <!-- Tweet Metrics (auto-fetched) -->
              <div v-if="post.metrics" class="mt-3 ml-13 grid grid-cols-3 md:grid-cols-6 gap-2">
                <div class="bg-surface-low rounded-lg px-3 py-2 text-center">
                  <div class="text-xs text-outline">{{ t('detail.views') }}</div>
                  <div class="text-sm font-bold text-on-surface">{{ fmt(post.metrics.views) }}</div>
                </div>
                <div class="bg-surface-low rounded-lg px-3 py-2 text-center">
                  <div class="text-xs text-outline">{{ t('detail.likes') }}</div>
                  <div class="text-sm font-bold text-red-500">{{ fmt(post.metrics.likes) }}</div>
                </div>
                <div class="bg-surface-low rounded-lg px-3 py-2 text-center">
                  <div class="text-xs text-outline">{{ t('detail.retweets') }}</div>
                  <div class="text-sm font-bold text-emerald-600">{{ fmt(post.metrics.retweets) }}</div>
                </div>
                <div class="bg-surface-low rounded-lg px-3 py-2 text-center">
                  <div class="text-xs text-outline">{{ t('detail.replies') }}</div>
                  <div class="text-sm font-bold text-blue-600">{{ fmt(post.metrics.replies) }}</div>
                </div>
                <div class="bg-surface-low rounded-lg px-3 py-2 text-center">
                  <div class="text-xs text-outline">{{ t('detail.quotes') }}</div>
                  <div class="text-sm font-bold text-on-surface-variant">{{ fmt(post.metrics.quotes) }}</div>
                </div>
                <div class="bg-surface-low rounded-lg px-3 py-2 text-center">
                  <div class="text-xs text-outline">{{ t('detail.bookmarks') }}</div>
                  <div class="text-sm font-bold text-on-surface-variant">{{ fmt(post.metrics.bookmarks) }}</div>
                </div>
              </div>
              <div v-else-if="post.loading" class="mt-3 ml-13 text-xs text-outline flex items-center gap-1">
                <span class="material-symbols-outlined text-sm animate-spin">progress_activity</span>
                {{ t('detail.fetching_metrics') }}
              </div>

              <!-- Delete (only for editors) -->
              <button
                v-if="canEdit"
                class="p-1.5 rounded-lg hover:bg-red-50 transition cursor-pointer opacity-0 group-hover:opacity-100"
                title="Delete"
                @click="removeCampaignPost(idx)"
              >
                <span class="material-symbols-outlined text-lg text-error">close</span>
              </button>
            </div>
          </div>

          <div v-else class="px-6 py-12 text-center">
            <span class="material-symbols-outlined text-3xl text-outline-variant">link_off</span>
            <p class="text-sm text-outline mt-2">{{ t('detail.campaign_empty') }}</p>
            <p v-if="canEdit" class="text-xs text-outline-variant mt-1">{{ t('detail.campaign_add_hint') }}</p>
          </div>
        </div>
      </div>

      <!-- Tab: Follow-up -->
      <div v-if="activeTab === 'followup'" class="space-y-4">
        <!-- Current Status -->
        <div class="bg-surface-card rounded-xl p-5 shadow-[0_20px_40px_rgba(77,65,223,0.04)]">
          <h3 class="font-headline font-bold text-on-surface mb-4">{{ t('detail.followup_update') }}</h3>
          <div class="flex items-center gap-4 mb-4">
            <span class="text-sm text-on-surface-variant">{{ t('detail.current_status') }}:</span>
            <StatusBadge v-if="kol.latest_collab_status" :status="kol.latest_collab_status" />
            <span v-else class="text-sm text-outline">{{ t('detail.no_collab') }}</span>
          </div>
          <!-- BD name -->
          <div v-if="latestCollab?.assigned_bd_name" class="flex items-center gap-4 mb-4">
            <span class="text-sm text-on-surface-variant">{{ t('detail.assigned_bd') }}:</span>
            <span class="text-sm font-medium text-on-surface">{{ latestCollab.assigned_bd_name }}</span>
          </div>
          <!-- Status change dropdown -->
          <div v-if="latestCollab" class="flex items-center gap-3">
            <span class="text-sm text-on-surface-variant">{{ t('detail.change_status') }}:</span>
            <select
              :value="followUpStatus"
              :disabled="statusChanging"
              class="px-3 py-2 rounded-lg bg-surface-low text-sm text-on-surface border-none focus:outline-none focus:ring-2 focus:ring-primary/20 min-h-[44px] cursor-pointer"
              @change="handleStatusChange(($event.target as HTMLSelectElement).value)"
            >
              <option v-for="opt in statusOptions" :key="opt.value" :value="opt.value">
                {{ opt.label }}
              </option>
            </select>
            <span v-if="statusChanging" class="material-symbols-outlined text-lg text-primary animate-spin"
              >progress_activity</span
            >
          </div>
          <div v-else class="text-sm text-outline">{{ t('detail.no_collab') }}</div>
        </div>

        <!-- Add Note -->
        <div class="bg-surface-card rounded-xl p-5 shadow-[0_20px_40px_rgba(77,65,223,0.04)]">
          <h3 class="font-headline font-bold text-on-surface mb-4">{{ t('detail.add_note') }}</h3>
          <div class="flex flex-col md:flex-row items-stretch md:items-center gap-3">
            <input
              v-model="followUpNote"
              type="text"
              :placeholder="t('detail.followup_note')"
              class="flex-1 px-3 py-2.5 rounded-lg bg-surface-low text-sm text-on-surface placeholder:text-outline border-none focus:outline-none focus:ring-2 focus:ring-primary/20 min-h-[44px]"
              @keyup.enter="addFollowUp"
            />
            <button
              class="px-4 py-2.5 rounded-lg bg-primary text-white text-sm font-medium hover:bg-primary-container transition cursor-pointer min-h-[44px]"
              @click="addFollowUp"
            >
              {{ t('detail.submit') }}
            </button>
          </div>
        </div>

        <!-- Note History -->
        <div class="bg-surface-card rounded-xl p-5 shadow-[0_20px_40px_rgba(77,65,223,0.04)]">
          <h3 class="font-headline font-bold text-on-surface mb-4">{{ t('detail.followup_history') }}</h3>
          <div v-if="followUpHistory.length" class="space-y-4">
            <div v-for="(item, idx) in followUpHistory" :key="idx" class="flex gap-3">
              <div class="flex flex-col items-center">
                <div class="w-2.5 h-2.5 rounded-full bg-primary mt-1.5"></div>
                <div v-if="idx < followUpHistory.length - 1" class="w-px flex-1 bg-outline-variant/30 mt-1"></div>
              </div>
              <div class="pb-5">
                <div class="flex items-center gap-2 mb-1">
                  <span class="text-sm font-semibold text-on-surface-variant">{{ item.time }}</span>
                  <span class="text-xs text-outline">{{ item.user }}</span>
                </div>
                <p v-if="item.note" class="text-sm text-on-surface-variant">{{ item.note }}</p>
              </div>
            </div>
          </div>
          <div v-else class="text-center py-8">
            <span class="material-symbols-outlined text-3xl text-outline-variant">inbox</span>
            <p class="text-sm text-outline mt-2">{{ t('detail.followup_empty') }}</p>
          </div>
        </div>
      </div>

      <!-- Tab: Notes -->
      <div v-if="activeTab === 'notes'" class="space-y-4">
        <div class="bg-surface-card rounded-xl p-5 shadow-[0_20px_40px_rgba(77,65,223,0.04)]">
          <h3 class="font-headline font-bold text-on-surface mb-4">{{ t('detail.notes_title') }}</h3>
          <div class="bg-surface-low rounded-lg p-4 text-sm text-on-surface-variant min-h-[120px]">
            {{ kol.notes || t('detail.notes_empty') }}
          </div>
        </div>
        <div class="bg-surface-card rounded-xl p-5 shadow-[0_20px_40px_rgba(77,65,223,0.04)]">
          <h3 class="font-headline text-sm font-bold text-on-surface mb-3">{{ t('detail.basic_info') }}</h3>
          <div class="space-y-2 text-sm">
            <div class="flex justify-between">
              <span class="text-outline">{{ t('detail.bd_contact') }}</span
              ><span class="text-on-surface">{{ kol.contact_person || '-' }}</span>
            </div>
            <div class="flex justify-between">
              <span class="text-outline">{{ t('detail.region') }}</span
              ><span class="text-on-surface">{{ kol.region_id || '-' }}</span>
            </div>
            <div class="flex justify-between">
              <span class="text-outline">{{ t('detail.source') }}</span
              ><span class="text-on-surface">{{ kol.source }}</span>
            </div>
            <div class="flex justify-between">
              <span class="text-outline">{{ t('detail.created') }}</span
              ><span class="text-on-surface">{{ fmtDate(kol.created_at) }}</span>
            </div>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>
