<script setup lang="ts">
import { reactive, ref } from 'vue'
import type { KOLFilter } from '@/types/kol'
import { useI18n } from '@/i18n'

const { t, locale } = useI18n()

defineProps<{
  showRegion?: boolean
}>()

const emit = defineEmits<{
  (e: 'filter-change', filters: KOLFilter & { platform?: string; collab_status?: string }): void
  (e: 'reset'): void
}>()

const expanded = ref(false)

const filters = reactive({
  keyword: '',
  region_id: '',
  platform: '',
  min_followers: undefined as number | undefined,
  max_followers: undefined as number | undefined,
  tags: [] as string[],
  collab_status: '', // '', 'yes', 'no'
  source: '', // '', 'crawler', 'manual'
})

const regionOptions = [
  { label: '全部区域', value: '' },
  { label: '美国', value: 'US' },
  { label: '中国', value: 'CN' },
  { label: '亚太', value: 'APAC' },
  { label: '日本', value: 'JP' },
  { label: '韩国', value: 'KR' },
  { label: '欧洲', value: 'EU' },
  { label: '拉美', value: 'LATAM' },
  { label: '中东非洲', value: 'MEA' },
]

const platformOptions = [
  { label: '全部平台', value: '' },
  { label: 'Twitter / X', value: 'twitter' },
  { label: 'YouTube', value: 'youtube' },
  { label: 'Telegram', value: 'telegram' },
  { label: 'Instagram', value: 'instagram' },
  { label: 'TikTok', value: 'tiktok' },
]

const followerPresets = [
  { label: '不限', min: undefined, max: undefined },
  { label: '< 10K', min: undefined, max: 10000 },
  { label: '10K - 100K', min: 10000, max: 100000 },
  { label: '100K - 500K', min: 100000, max: 500000 },
  { label: '500K - 1M', min: 500000, max: 1000000 },
  { label: '> 1M', min: 1000000, max: undefined },
]

const collabOptions = [
  { label: '全部', value: '' },
  { label: '已合作', value: 'yes' },
  { label: '未合作', value: 'no' },
]

const productTags = ['Swap', 'Meme', 'RWA', 'Card', 'Future', 'Earn', 'US Stocks', 'QR Payment', 'Predictive Market']
const cryptoTags = ['DeFi', 'NFT', 'Trading', 'AI', 'Gaming', 'Infrastructure', 'Analysis', 'VC']
const tagOptions = [...productTags, ...cryptoTags]

const sourceOptions = [
  { label: locale.value === 'zh' ? '全部来源' : 'All Sources', value: '' },
  { label: locale.value === 'zh' ? '爬虫抓取' : 'Crawler', value: 'crawler' },
  { label: locale.value === 'zh' ? '内部导入' : 'Manual', value: 'manual' },
]

function toggleTag(tag: string) {
  const idx = filters.tags.indexOf(tag)
  if (idx >= 0) filters.tags.splice(idx, 1)
  else filters.tags.push(tag)
  handleSearch()
}

function setFollowerPreset(min: number | undefined, max: number | undefined) {
  filters.min_followers = min
  filters.max_followers = max
  handleSearch()
}

function setSource(value: string) {
  filters.source = value
  handleSearch()
}

function setCollabStatus(value: string) {
  filters.collab_status = value
  handleSearch()
}

function handleSearch() {
  const cleaned: any = {}
  if (filters.keyword) cleaned.keyword = filters.keyword
  if (filters.region_id) cleaned.region_id = filters.region_id
  if (filters.platform) cleaned.platform = filters.platform
  if (filters.min_followers !== undefined) cleaned.min_followers = filters.min_followers
  if (filters.max_followers !== undefined) cleaned.max_followers = filters.max_followers
  if (filters.tags.length > 0) cleaned.tags = [...filters.tags]
  if (filters.collab_status) cleaned.collab_status = filters.collab_status
  if (filters.source) cleaned.source = filters.source
  emit('filter-change', cleaned)
}

function handleReset() {
  filters.keyword = ''
  filters.region_id = ''
  filters.platform = ''
  filters.min_followers = undefined
  filters.max_followers = undefined
  filters.tags = []
  filters.collab_status = ''
  filters.source = ''
  expanded.value = false
  emit('reset')
}

const activeFilterCount = ref(0)
function countActiveFilters(): number {
  let c = 0
  if (filters.region_id) c++
  if (filters.platform) c++
  if (filters.min_followers !== undefined || filters.max_followers !== undefined) c++
  if (filters.tags.length) c++
  if (filters.collab_status) c++
  return c
}
</script>

<template>
  <div class="mb-5 font-body">
    <!-- Row 1: Search + Quick Actions -->
    <div class="flex flex-col md:flex-row items-stretch md:items-center gap-3 mb-3">
      <div class="relative flex-1 md:max-w-md">
        <span class="material-symbols-outlined absolute left-3.5 top-1/2 -translate-y-1/2 text-outline text-lg"
          >search</span
        >
        <input
          v-model="filters.keyword"
          type="text"
          :placeholder="t('filter.search')"
          class="w-full pl-10 pr-4 py-2.5 rounded-xl bg-surface-low text-sm text-on-surface placeholder:text-outline focus:outline-none focus:ring-2 focus:ring-primary/20 transition"
          @keyup.enter="handleSearch"
        />
      </div>

      <div class="flex items-center gap-3 flex-wrap">
        <!-- Region (always show, not just admin) -->
        <select
          v-if="showRegion"
          v-model="filters.region_id"
          @change="handleSearch"
          class="px-3 py-2.5 rounded-xl bg-surface-low text-sm text-on-surface border-none focus:outline-none focus:ring-2 focus:ring-primary/20 transition appearance-none cursor-pointer min-h-[44px]"
        >
          <option v-for="opt in regionOptions" :key="opt.value" :value="opt.value">{{ opt.label }}</option>
        </select>

        <!-- Platform -->
        <select
          v-model="filters.platform"
          @change="handleSearch"
          class="px-3 py-2.5 rounded-xl bg-surface-low text-sm text-on-surface border-none focus:outline-none focus:ring-2 focus:ring-primary/20 transition appearance-none cursor-pointer min-h-[44px]"
        >
          <option v-for="opt in platformOptions" :key="opt.value" :value="opt.value">{{ opt.label }}</option>
        </select>

        <!-- Toggle more filters -->
        <button
          @click="expanded = !expanded"
          :class="[
            'flex items-center gap-1.5 px-4 py-2.5 rounded-xl text-sm font-medium transition cursor-pointer min-h-[44px]',
            expanded ? 'bg-primary text-white' : 'bg-surface-low text-on-surface-variant hover:bg-surface-high',
          ]"
        >
          <span class="material-symbols-outlined text-lg">tune</span>
          {{ t('filter.btn_filter') }}
          <span
            v-if="countActiveFilters() > 0"
            class="ml-0.5 w-5 h-5 rounded-full bg-white/20 text-xs flex items-center justify-center"
          >
            {{ countActiveFilters() }}
          </span>
        </button>

        <button
          @click="handleSearch"
          class="px-5 py-2.5 rounded-xl bg-primary text-white text-sm font-semibold hover:bg-primary-container transition cursor-pointer min-h-[44px]"
        >
          搜索
        </button>
      </div>
    </div>

    <!-- Row 2: Expanded Filters -->
    <div v-if="expanded" class="bg-surface-card rounded-xl p-5 shadow-[0_20px_40px_rgba(77,65,223,0.04)] space-y-4">
      <!-- Tags: Product -->
      <div>
        <div class="text-xs text-outline uppercase tracking-wider font-medium mb-2">
          <span class="text-primary mr-2">Product</span>{{ t('filter.tags') }}
        </div>
        <div class="flex flex-wrap gap-1.5 mb-2">
          <button
            v-for="tag in productTags"
            :key="'p-' + tag"
            @click="toggleTag(tag)"
            :class="[
              'px-3 py-1 rounded-full text-xs font-medium transition cursor-pointer',
              filters.tags.includes(tag)
                ? 'bg-primary text-white'
                : 'bg-primary-fixed/40 text-primary hover:bg-primary-fixed',
            ]"
          >
            {{ tag }}
          </button>
        </div>
        <div class="flex flex-wrap gap-1.5">
          <button
            v-for="tag in cryptoTags"
            :key="'c-' + tag"
            @click="toggleTag(tag)"
            :class="[
              'px-3 py-1 rounded-full text-xs font-medium transition cursor-pointer',
              filters.tags.includes(tag)
                ? 'bg-primary text-white'
                : 'bg-surface-low text-on-surface-variant hover:bg-surface-high',
            ]"
          >
            {{ tag }}
          </button>
        </div>
      </div>

      <div class="flex flex-col md:flex-row flex-wrap gap-4 md:gap-6">
        <!-- Follower Range -->
        <div>
          <div class="text-xs text-outline uppercase tracking-wider font-medium mb-2">{{ t('filter.followers') }}</div>
          <div class="flex flex-wrap gap-1.5">
            <button
              v-for="preset in followerPresets"
              :key="preset.label"
              @click="setFollowerPreset(preset.min, preset.max)"
              :class="[
                'px-3 py-1 rounded-full text-xs font-medium transition cursor-pointer',
                filters.min_followers === preset.min && filters.max_followers === preset.max
                  ? 'bg-primary text-white'
                  : 'bg-surface-low text-on-surface-variant hover:bg-surface-high',
              ]"
            >
              {{ preset.label }}
            </button>
          </div>
        </div>

        <!-- Source -->
        <div>
          <div class="text-xs text-outline uppercase tracking-wider font-medium mb-2">
            {{ locale === 'zh' ? '数据来源' : 'Source' }}
          </div>
          <div class="flex gap-1.5">
            <button
              v-for="opt in sourceOptions"
              :key="opt.value"
              @click="setSource(opt.value)"
              :class="[
                'px-3 py-1 rounded-full text-xs font-medium transition cursor-pointer',
                filters.source === opt.value
                  ? 'bg-primary text-white'
                  : 'bg-surface-low text-on-surface-variant hover:bg-surface-high',
              ]"
            >
              {{ opt.label }}
            </button>
          </div>
        </div>

        <!-- Collaboration Status -->
        <div>
          <div class="text-xs text-outline uppercase tracking-wider font-medium mb-2">
            {{ t('filter.collab_status') }}
          </div>
          <div class="flex gap-1.5">
            <button
              v-for="opt in collabOptions"
              :key="opt.value"
              @click="setCollabStatus(opt.value)"
              :class="[
                'px-3 py-1 rounded-full text-xs font-medium transition cursor-pointer',
                filters.collab_status === opt.value
                  ? 'bg-primary text-white'
                  : 'bg-surface-low text-on-surface-variant hover:bg-surface-high',
              ]"
            >
              {{ opt.label }}
            </button>
          </div>
        </div>
      </div>

      <!-- Reset -->
      <div class="flex justify-end pt-2">
        <button @click="handleReset" class="text-sm text-outline hover:text-error transition cursor-pointer">
          {{ t('filter.clear_all') }}
        </button>
      </div>
    </div>
  </div>
</template>
