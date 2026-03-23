<script setup lang="ts">
import { onMounted, ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useKOLStore } from '@/stores/kol'
import { useAuthStore } from '@/stores/auth'
import { UserRole } from '@/types/user'
import { useI18n } from '@/i18n'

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
const canEdit = computed(() => role.value !== UserRole.BD_PARTTIME)

const primaryPlatform = computed(() => {
  if (!kol.value?.platforms?.length) return null
  return kol.value.platforms.find(p => p.platform === 'twitter') || kol.value.platforms[0]
})

// Follow-up
const followUpStatus = ref('contacted')
const followUpNote = ref('')
const followUpHistory = ref([
  { status: 'contacted', note: '已通过 TG 联系，等待回复', time: '2026-03-19 14:30', user: 'Admin' },
  { status: 'pending', note: '从 KOL 池中标记跟进', time: '2026-03-18 10:00', user: 'Admin' },
])

const statusOptions = [
  { label: '待联系', value: 'pending', color: 'bg-slate-100 text-slate-600' },
  { label: '已联系', value: 'contacted', color: 'bg-blue-100 text-blue-700' },
  { label: '沟通中', value: 'negotiating', color: 'bg-amber-100 text-amber-700' },
  { label: '已合作', value: 'agreed', color: 'bg-emerald-100 text-emerald-700' },
  { label: '内容审核', value: 'content_review', color: 'bg-orange-100 text-orange-700' },
  { label: '已发布', value: 'published', color: 'bg-emerald-100 text-emerald-700' },
  { label: '已结算', value: 'paid', color: 'bg-emerald-100 text-emerald-700' },
  { label: '暂搁置', value: 'on_hold', color: 'bg-red-100 text-red-700' },
]

function statusLabel(val: string) { return statusOptions.find(o => o.value === val)?.label || val }
function statusColor(val: string) { return statusOptions.find(o => o.value === val)?.color || 'bg-slate-100 text-slate-600' }

function addFollowUp() {
  if (!followUpStatus.value) return
  followUpHistory.value.unshift({
    status: followUpStatus.value,
    note: followUpNote.value,
    time: new Date().toLocaleString('zh-CN'),
    user: authStore.user?.full_name || '-',
  })
  followUpNote.value = ''
}

onMounted(async () => {
  loading.value = true
  try { await kolStore.fetchKOL(kolId) } finally { loading.value = false }
})

function fmt(num: number | null | undefined): string {
  if (num == null) return '-'
  if (num >= 1_000_000) return (num / 1_000_000).toFixed(1) + 'M'
  if (num >= 1_000) return (num / 1_000).toFixed(1) + 'K'
  return String(num)
}

function fmtDate(d: string | null | undefined): string {
  if (!d) return '-'
  return new Date(d).toLocaleDateString('zh-CN', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })
}

// Mock audience data for demo
const audienceData = {
  regions: [
    { name: '美国', pct: 32 },
    { name: '中国', pct: 18 },
    { name: '印度', pct: 12 },
    { name: '英国', pct: 8 },
    { name: '其他', pct: 30 },
  ],
  languages: [
    { name: '英语', pct: 65 },
    { name: '中文', pct: 20 },
    { name: '其他', pct: 15 },
  ],
}

// Mock recent posts
const recentPosts = [
  { text: 'Thread on the future of L2s and data availability...', views: 128000, likes: 4200, retweets: 890, time: '2026-03-21 18:30' },
  { text: 'New research paper on account abstraction published...', views: 85000, likes: 2800, retweets: 520, time: '2026-03-20 14:00' },
  { text: 'Thoughts on the current state of DeFi governance...', views: 62000, likes: 1900, retweets: 310, time: '2026-03-19 09:15' },
]

// Campaign posts / 活动记录
const campaignPosts = ref<{ name: string; url: string; added_at: string; added_by: string }[]>([
  { name: 'Q1 DeFi 推广', url: 'https://x.com/example/status/123456', added_at: '2026-03-18 16:00', added_by: 'Admin' },
  { name: 'NFT Launch 活动', url: 'https://x.com/example/status/789012', added_at: '2026-03-10 10:30', added_by: '张经理' },
])
const newCampaignName = ref('')
const newCampaignUrl = ref('')

function addCampaignPost() {
  if (!newCampaignName.value.trim() || !newCampaignUrl.value.trim()) return
  campaignPosts.value.unshift({
    name: newCampaignName.value.trim(),
    url: newCampaignUrl.value.trim(),
    added_at: new Date().toLocaleString('zh-CN'),
    added_by: authStore.user?.full_name || '-',
  })
  newCampaignName.value = ''
  newCampaignUrl.value = ''
}

function removeCampaignPost(idx: number) {
  campaignPosts.value.splice(idx, 1)
}

const tabs = computed(() => [
  { key: 'overview', label: t('detail.tab_overview'), icon: 'dashboard' },
  { key: 'audience', label: t('detail.tab_audience'), icon: 'groups' },
  { key: 'content', label: t('detail.tab_content'), icon: 'article' },
  { key: 'campaigns', label: t('detail.tab_campaigns'), icon: 'link' },
  { key: 'followup', label: t('detail.tab_followup'), icon: 'task_alt' },
  { key: 'notes', label: t('detail.tab_notes'), icon: 'edit_note' },
])
</script>

<template>
  <div class="font-body" v-loading="loading">
    <template v-if="kol">
      <!-- Top Bar -->
      <div class="flex items-center justify-between mb-6">
        <button @click="router.push('/kols')" class="flex items-center gap-1 text-sm text-on-surface-variant hover:text-primary transition cursor-pointer">
          <span class="material-symbols-outlined text-lg">arrow_back</span>
          {{ t('detail.back') }}
        </button>
        <button v-if="canEdit" @click="router.push(`/kols/${kolId}/edit`)" class="flex items-center gap-2 px-4 py-2 rounded-full bg-surface-low text-sm text-on-surface-variant font-medium hover:bg-surface-high transition cursor-pointer">
          <span class="material-symbols-outlined text-lg">edit</span>
          编辑
        </button>
      </div>

      <!-- Profile Header -->
      <div class="bg-surface-card rounded-2xl shadow-[0_20px_40px_rgba(77,65,223,0.04)] p-6 mb-6">
        <div class="flex items-start gap-5">
          <!-- Avatar -->
          <div class="w-16 h-16 rounded-2xl bg-primary-fixed flex items-center justify-center shrink-0">
            <span class="text-primary font-bold text-2xl">{{ kol.name[0] }}</span>
          </div>
          <!-- Info -->
          <div class="flex-1 min-w-0">
            <div class="flex items-center gap-3 mb-1">
              <h1 class="font-headline text-2xl font-extrabold text-on-surface tracking-tight">{{ kol.name }}</h1>
              <span v-if="primaryPlatform" :class="['px-2.5 py-0.5 rounded-full text-xs font-medium', statusColor(followUpStatus)]">
                {{ statusLabel(followUpStatus) }}
              </span>
            </div>
            <div v-if="primaryPlatform" class="flex items-center gap-2 mb-3">
              <a :href="primaryPlatform.url || '#'" target="_blank" class="text-sm text-primary hover:underline">@{{ primaryPlatform.handle }}</a>
              <span class="text-xs text-outline">·</span>
              <span class="text-xs text-outline">{{ kol.region_id || 'Unknown' }}</span>
              <span class="text-xs text-outline">·</span>
              <span class="text-xs text-outline">{{ kol.source }}</span>
            </div>
            <!-- Tags -->
            <div class="flex gap-1.5 flex-wrap">
              <span v-for="tag in kol.tags" :key="tag" class="px-2.5 py-0.5 rounded-full bg-primary-fixed/60 text-primary text-xs font-medium">{{ tag }}</span>
            </div>
          </div>
          <!-- Key Stats -->
          <div class="hidden lg:flex items-center gap-6 shrink-0">
            <div class="text-center">
              <div class="text-2xl font-extrabold font-headline text-on-surface">{{ fmt(primaryPlatform?.followers) }}</div>
              <div class="text-[10px] text-outline uppercase tracking-wider font-medium mt-0.5">Followers</div>
            </div>
            <div class="w-px h-10 bg-outline-variant/30"></div>
            <div class="text-center">
              <div class="text-2xl font-extrabold font-headline text-primary">{{ primaryPlatform?.engagement_rate || '-' }}%</div>
              <div class="text-[10px] text-outline uppercase tracking-wider font-medium mt-0.5">Engagement</div>
            </div>
            <div class="w-px h-10 bg-outline-variant/30"></div>
            <div class="text-center">
              <div class="text-2xl font-extrabold font-headline text-on-surface">{{ fmt(primaryPlatform?.avg_views_7d) }}</div>
              <div class="text-[10px] text-outline uppercase tracking-wider font-medium mt-0.5">7d Avg Views</div>
            </div>
          </div>
        </div>
      </div>

      <!-- Tabs -->
      <div class="flex items-center gap-1 mb-6 border-b border-outline-variant/20 pb-px overflow-x-auto">
        <button
          v-for="tab in tabs" :key="tab.key"
          @click="activeTab = tab.key"
          :class="[
            'flex items-center gap-1.5 px-4 py-2.5 text-sm font-medium transition cursor-pointer whitespace-nowrap -mb-px',
            activeTab === tab.key
              ? 'text-primary border-b-2 border-primary'
              : 'text-on-surface-variant hover:text-on-surface'
          ]"
        >
          <span class="material-symbols-outlined text-lg">{{ tab.icon }}</span>
          {{ tab.label }}
        </button>
      </div>

      <!-- Tab: Overview -->
      <div v-if="activeTab === 'overview'" class="space-y-6">
        <!-- Platform Cards -->
        <div class="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          <div v-for="plat in kol.platforms" :key="plat.id" class="bg-surface-card rounded-xl p-5 shadow-[0_20px_40px_rgba(77,65,223,0.04)]">
            <div class="flex items-center justify-between mb-4">
              <div class="flex items-center gap-2">
                <span class="material-symbols-outlined text-lg text-primary">
                  {{ plat.platform === 'twitter' ? 'tag' : plat.platform === 'youtube' ? 'play_circle' : plat.platform === 'telegram' ? 'send' : 'public' }}
                </span>
                <span class="text-sm font-semibold text-on-surface capitalize">{{ plat.platform }}</span>
              </div>
              <a v-if="plat.url" :href="plat.url" target="_blank" class="text-xs text-primary hover:underline">@{{ plat.handle }}</a>
            </div>
            <div class="grid grid-cols-2 gap-3">
              <div class="bg-surface-low rounded-lg p-3">
                <div class="text-[10px] text-outline uppercase tracking-wider font-medium">Followers</div>
                <div class="text-lg font-bold font-headline text-on-surface mt-0.5">{{ fmt(plat.followers) }}</div>
              </div>
              <div class="bg-surface-low rounded-lg p-3">
                <div class="text-[10px] text-outline uppercase tracking-wider font-medium">互动率</div>
                <div class="text-lg font-bold font-headline text-primary mt-0.5">{{ plat.engagement_rate || '-' }}%</div>
              </div>
              <div class="bg-surface-low rounded-lg p-3">
                <div class="text-[10px] text-outline uppercase tracking-wider font-medium">7d 浏览</div>
                <div class="text-lg font-bold font-headline text-on-surface mt-0.5">{{ fmt(plat.avg_views_7d) }}</div>
              </div>
              <div class="bg-surface-low rounded-lg p-3">
                <div class="text-[10px] text-outline uppercase tracking-wider font-medium">7d 点赞</div>
                <div class="text-lg font-bold font-headline text-on-surface mt-0.5">{{ fmt(plat.avg_likes_7d) }}</div>
              </div>
              <div class="bg-surface-low rounded-lg p-3">
                <div class="text-[10px] text-outline uppercase tracking-wider font-medium">7d 转发</div>
                <div class="text-lg font-bold font-headline text-on-surface mt-0.5">{{ fmt(plat.avg_retweets_7d) }}</div>
              </div>
              <div class="bg-surface-low rounded-lg p-3">
                <div class="text-[10px] text-outline uppercase tracking-wider font-medium">最近发帖</div>
                <div class="text-sm font-medium text-on-surface mt-0.5">{{ fmtDate(plat.last_post_time) }}</div>
              </div>
            </div>
          </div>
        </div>

        <!-- Quick Info -->
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-4">
          <!-- Contact -->
          <div class="bg-surface-card rounded-xl p-5 shadow-[0_20px_40px_rgba(77,65,223,0.04)]">
            <h3 class="font-headline text-sm font-bold text-on-surface mb-3 flex items-center gap-2">
              <span class="material-symbols-outlined text-lg text-outline">contact_mail</span>
              {{ t('detail.contact_info') }}
            </h3>
            <div v-if="Object.keys(kol.contact_info || {}).length" class="space-y-2">
              <div v-for="(val, key) in kol.contact_info" :key="key" class="flex items-center justify-between text-sm">
                <span class="text-outline capitalize">{{ key }}</span>
                <span class="text-on-surface font-medium">{{ val }}</span>
              </div>
            </div>
            <p v-else class="text-sm text-outline">{{ t('detail.no_contact') }}</p>
          </div>
          <!-- Pricing -->
          <div class="bg-surface-card rounded-xl p-5 shadow-[0_20px_40px_rgba(77,65,223,0.04)]">
            <h3 class="font-headline text-sm font-bold text-on-surface mb-3 flex items-center gap-2">
              <span class="material-symbols-outlined text-lg text-outline">payments</span>
              {{ t('detail.pricing') }}
            </h3>
            <div v-if="Object.keys(kol.pricing || {}).length" class="space-y-2">
              <div v-for="(val, key) in kol.pricing" :key="key" class="flex items-center justify-between text-sm">
                <span class="text-outline capitalize">{{ key }}</span>
                <span class="text-on-surface font-medium">${{ val }}</span>
              </div>
            </div>
            <p v-else class="text-sm text-outline">{{ t('detail.no_pricing') }}</p>
          </div>
        </div>
      </div>

      <!-- Tab: Audience -->
      <div v-if="activeTab === 'audience'" class="space-y-6">
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <!-- Region Distribution -->
          <div class="bg-surface-card rounded-xl p-6 shadow-[0_20px_40px_rgba(77,65,223,0.04)]">
            <h3 class="font-headline font-bold text-on-surface mb-4">{{ t('detail.audience_region') }}</h3>
            <div class="space-y-3">
              <div v-for="r in audienceData.regions" :key="r.name" class="flex items-center gap-3">
                <span class="text-sm text-on-surface-variant w-12">{{ r.name }}</span>
                <div class="flex-1 h-2 bg-surface-low rounded-full overflow-hidden">
                  <div class="h-full bg-primary rounded-full transition-all" :style="{ width: r.pct + '%' }"></div>
                </div>
                <span class="text-sm font-semibold text-on-surface w-10 text-right">{{ r.pct }}%</span>
              </div>
            </div>
          </div>
          <!-- Language -->
          <div class="bg-surface-card rounded-xl p-6 shadow-[0_20px_40px_rgba(77,65,223,0.04)]">
            <h3 class="font-headline font-bold text-on-surface mb-4">{{ t('detail.audience_lang') }}</h3>
            <div class="space-y-3">
              <div v-for="l in audienceData.languages" :key="l.name" class="flex items-center gap-3">
                <span class="text-sm text-on-surface-variant w-12">{{ l.name }}</span>
                <div class="flex-1 h-2 bg-surface-low rounded-full overflow-hidden">
                  <div class="h-full bg-secondary rounded-full transition-all" :style="{ width: l.pct + '%' }"></div>
                </div>
                <span class="text-sm font-semibold text-on-surface w-10 text-right">{{ l.pct }}%</span>
              </div>
            </div>
          </div>
        </div>
        <div class="bg-surface-low rounded-xl p-6 text-center">
          <span class="material-symbols-outlined text-3xl text-outline-variant">analytics</span>
          <p class="text-sm text-outline mt-2">{{ locale === 'zh' ? '更详细的受众洞察即将上线' : 'More audience insights coming soon' }}</p>
        </div>
      </div>

      <!-- Tab: Content -->
      <div v-if="activeTab === 'content'" class="space-y-4">
        <div class="bg-surface-card rounded-xl shadow-[0_20px_40px_rgba(77,65,223,0.04)] overflow-hidden">
          <div class="px-6 py-4 flex items-center justify-between">
            <h3 class="font-headline font-bold text-on-surface">{{ t('detail.recent_content') }}</h3>
            <span class="text-xs text-outline">Source: Twitter</span>
          </div>
          <div v-for="(post, idx) in recentPosts" :key="idx"
            :class="['px-6 py-4 hover:bg-surface-low transition', { 'border-t border-outline-variant/20': idx > 0 }]"
          >
            <p class="text-sm text-on-surface mb-3">{{ post.text }}</p>
            <div class="flex items-center gap-5 text-xs text-outline">
              <span class="flex items-center gap-1">
                <span class="material-symbols-outlined text-sm">visibility</span>
                {{ fmt(post.views) }}
              </span>
              <span class="flex items-center gap-1">
                <span class="material-symbols-outlined text-sm">favorite</span>
                {{ fmt(post.likes) }}
              </span>
              <span class="flex items-center gap-1">
                <span class="material-symbols-outlined text-sm">repeat</span>
                {{ fmt(post.retweets) }}
              </span>
              <span class="ml-auto">{{ post.time }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Tab: Campaign Posts / 活动记录 -->
      <div v-if="activeTab === 'campaigns'" class="space-y-4">
        <!-- Add form (only for users with edit permission) -->
        <div v-if="canEdit" class="bg-surface-card rounded-xl p-5 shadow-[0_20px_40px_rgba(77,65,223,0.04)]">
          <h3 class="font-headline font-bold text-on-surface mb-4">{{ t('detail.campaign_add') }}</h3>
          <div class="flex items-center gap-3">
            <input
              v-model="newCampaignName"
              type="text"
              :placeholder="locale === 'zh' ? '活动名称（如：Q2 DeFi 推广）' : 'Campaign name (e.g. Q2 DeFi Push)'"
              class="flex-1 px-3 py-2.5 rounded-lg bg-surface-low text-sm text-on-surface placeholder:text-outline border-none focus:outline-none focus:ring-2 focus:ring-primary/20"
            />
            <input
              v-model="newCampaignUrl"
              type="text"
              :placeholder="locale === 'zh' ? '推文链接' : 'Post URL (https://x.com/...)'"
              class="flex-[2] px-3 py-2.5 rounded-lg bg-surface-low text-sm text-on-surface placeholder:text-outline border-none focus:outline-none focus:ring-2 focus:ring-primary/20"
              @keyup.enter="addCampaignPost"
            />
            <button
              @click="addCampaignPost"
              :disabled="!newCampaignName.trim() || !newCampaignUrl.trim()"
              class="flex items-center gap-1.5 px-4 py-2.5 rounded-lg bg-primary text-white text-sm font-medium hover:bg-primary-container transition cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed"
            >
              <span class="material-symbols-outlined text-lg">add_link</span>
              添加
            </button>
          </div>
        </div>

        <!-- List -->
        <div class="bg-surface-card rounded-xl shadow-[0_20px_40px_rgba(77,65,223,0.04)] overflow-hidden">
          <div class="px-6 py-4 flex items-center justify-between">
            <h3 class="font-headline font-bold text-on-surface">{{ t('detail.campaign_records') }}</h3>
            <span class="text-xs text-outline">共 {{ campaignPosts.length }} 条</span>
          </div>

          <div v-if="campaignPosts.length">
            <div
              v-for="(post, idx) in campaignPosts" :key="idx"
              :class="['flex items-center gap-4 px-6 py-4 hover:bg-surface-low transition group', { 'border-t border-outline-variant/20': idx > 0 }]"
            >
              <!-- Icon -->
              <div class="w-9 h-9 rounded-lg bg-primary-fixed flex items-center justify-center shrink-0">
                <span class="material-symbols-outlined text-primary text-lg">campaign</span>
              </div>

              <!-- Info -->
              <div class="flex-1 min-w-0">
                <div class="text-sm font-semibold text-on-surface">{{ post.name }}</div>
                <a :href="post.url" target="_blank" class="text-xs text-primary hover:underline truncate block mt-0.5">
                  {{ post.url }}
                </a>
              </div>

              <!-- Meta -->
              <div class="text-right shrink-0">
                <div class="text-xs text-outline">{{ post.added_by }}</div>
                <div class="text-xs text-outline-variant mt-0.5">{{ post.added_at }}</div>
              </div>

              <!-- Delete (only for editors) -->
              <button
                v-if="canEdit"
                @click="removeCampaignPost(idx)"
                class="p-1.5 rounded-lg hover:bg-red-50 transition cursor-pointer opacity-0 group-hover:opacity-100"
                title="删除"
              >
                <span class="material-symbols-outlined text-lg text-error">close</span>
              </button>
            </div>
          </div>

          <div v-else class="px-6 py-12 text-center">
            <span class="material-symbols-outlined text-3xl text-outline-variant">link_off</span>
            <p class="text-sm text-outline mt-2">{{ t('detail.campaign_empty') }}</p>
            <p v-if="canEdit" class="text-xs text-outline-variant mt-1">{{ locale === 'zh' ? '在上方录入合作后发布的推文链接' : 'Add campaign post URLs above' }}</p>
          </div>
        </div>
      </div>

      <!-- Tab: Follow-up -->
      <div v-if="activeTab === 'followup'" class="space-y-4">
        <!-- Status Update Form -->
        <div class="bg-surface-card rounded-xl p-5 shadow-[0_20px_40px_rgba(77,65,223,0.04)]">
          <h3 class="font-headline font-bold text-on-surface mb-4">{{ t('detail.followup_update') }}</h3>
          <div class="flex items-center gap-3">
            <select v-model="followUpStatus" class="px-3 py-2 rounded-lg bg-surface-low text-sm text-on-surface border-none focus:outline-none focus:ring-2 focus:ring-primary/20">
              <option v-for="opt in statusOptions" :key="opt.value" :value="opt.value">{{ opt.label }}</option>
            </select>
            <input
              v-model="followUpNote"
              type="text"
              :placeholder="t('detail.followup_note')"
              class="flex-1 px-3 py-2 rounded-lg bg-surface-low text-sm text-on-surface placeholder:text-outline border-none focus:outline-none focus:ring-2 focus:ring-primary/20"
              @keyup.enter="addFollowUp"
            />
            <button @click="addFollowUp" class="px-4 py-2 rounded-lg bg-primary text-white text-sm font-medium hover:bg-primary-container transition cursor-pointer">
              提交
            </button>
          </div>
        </div>

        <!-- Timeline -->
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
                  <span :class="['text-xs font-medium px-2 py-0.5 rounded-full', statusColor(item.status)]">
                    {{ statusLabel(item.status) }}
                  </span>
                  <span class="text-xs text-outline">{{ item.user }} · {{ item.time }}</span>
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
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-4">
          <div class="bg-surface-card rounded-xl p-5 shadow-[0_20px_40px_rgba(77,65,223,0.04)]">
            <h3 class="font-headline text-sm font-bold text-on-surface mb-3">{{ t('detail.basic_info') }}</h3>
            <div class="space-y-2 text-sm">
              <div class="flex justify-between"><span class="text-outline">{{ locale === 'zh' ? '联系人' : 'Contact' }}</span><span class="text-on-surface">{{ kol.contact_person || '-' }}</span></div>
              <div class="flex justify-between"><span class="text-outline">{{ locale === 'zh' ? '区域' : 'Region' }}</span><span class="text-on-surface">{{ kol.region_id || '-' }}</span></div>
              <div class="flex justify-between"><span class="text-outline">{{ locale === 'zh' ? '来源' : 'Source' }}</span><span class="text-on-surface">{{ kol.source }}</span></div>
              <div class="flex justify-between"><span class="text-outline">{{ locale === 'zh' ? '录入时间' : 'Created' }}</span><span class="text-on-surface">{{ fmtDate(kol.created_at) }}</span></div>
            </div>
          </div>
          <div class="bg-surface-card rounded-xl p-5 shadow-[0_20px_40px_rgba(77,65,223,0.04)]">
            <h3 class="font-headline text-sm font-bold text-on-surface mb-3">联系方式</h3>
            <div v-if="Object.keys(kol.contact_info || {}).length" class="space-y-2 text-sm">
              <div v-for="(val, key) in kol.contact_info" :key="key" class="flex justify-between">
                <span class="text-outline capitalize">{{ key }}</span>
                <span class="text-on-surface">{{ val }}</span>
              </div>
            </div>
            <p v-else class="text-sm text-outline">暂无</p>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>
