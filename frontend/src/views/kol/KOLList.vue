<script setup lang="ts">
import { ref, onMounted, watch, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useKOLStore } from '@/stores/kol'
import { useAuthStore } from '@/stores/auth'
import KOLFilterPanel from '@/components/KOLFilterPanel.vue'
import StatusBadge from '@/components/StatusBadge.vue'
import type { KOL, KOLFilter } from '@/types/kol'
import { UserRole } from '@/types/user'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useI18n } from '@/i18n'

const { t, locale } = useI18n()
const router = useRouter()
const route = useRoute()
const kolStore = useKOLStore()
const authStore = useAuthStore()

const role = computed(() => authStore.user?.role)
const canCreate = computed(() => true)
const canEdit = computed(() => true)
const canDelete = computed(() => role.value === UserRole.ADMIN || role.value === UserRole.REGIONAL_MANAGER)
const canExport = computed(() => role.value === UserRole.ADMIN || role.value === UserRole.REGIONAL_MANAGER)
const showRegionFilter = computed(() => role.value === UserRole.ADMIN)

// Status filter from URL query (e.g. /kols?status=pending or /kols?collab_status=contacted)
const statusFromUrl = ref((route.query.status as string) || '')
const collabStatusFromUrl = ref((route.query.collab_status as string) || '')

function statusLabel(key: string): string {
  const map: Record<string, string> = {
    pending: 'dash.pending',
    in_progress: 'dash.in_progress',
    completed: 'dash.completed',
  }
  return map[key] ? t(map[key]) : key
}

function clearStatusFilter() {
  statusFromUrl.value = ''
  collabStatusFromUrl.value = ''
  kolStore.resetFilters()
  kolStore.fetchKOLs()
  router.replace({ query: {} })
}

// Local filter state for frontend filtering (mock mode)
const localFilters = ref<Record<string, any>>({})

onMounted(() => {
  if (collabStatusFromUrl.value) {
    kolStore.setFilters({ collab_status: collabStatusFromUrl.value })
  }
  kolStore.fetchKOLs()
})

watch(
  () => [kolStore.page, kolStore.pageSize],
  () => kolStore.fetchKOLs(),
)

function handleFilterChange(filters: any) {
  localFilters.value = filters
  // Pass filters to store and re-fetch from API
  kolStore.setFilters(filters)
  kolStore.fetchKOLs()
}

function handleFilterReset() {
  localFilters.value = {}
  kolStore.resetFilters()
  kolStore.fetchKOLs()
}

// Frontend-filtered list (since mock returns all KOLs)
const filteredKols = computed(() => {
  let list = kolStore.kols
  const f = localFilters.value

  if (f.keyword) {
    const kw = f.keyword.toLowerCase()
    list = list.filter(
      (k) =>
        k.name.toLowerCase().includes(kw) ||
        (k.platforms || []).some((p) => p.handle?.toLowerCase().includes(kw)) ||
        (k.tags || []).some((t) => t.toLowerCase().includes(kw)),
    )
  }

  if (f.region_id) {
    list = list.filter((k) => k.region_id === f.region_id)
  }

  if (f.platform) {
    list = list.filter((k) => (k.platforms || []).some((p) => p.platform === f.platform))
  }

  if (f.tags && f.tags.length > 0) {
    list = list.filter((k) => f.tags.some((t: string) => (k.tags || []).includes(t)))
  }

  if (f.min_followers !== undefined) {
    list = list.filter((k) => {
      const p = primaryPlatform(k)
      return p && (p.followers || 0) >= f.min_followers
    })
  }

  if (f.max_followers !== undefined) {
    list = list.filter((k) => {
      const p = primaryPlatform(k)
      return p && (p.followers || 0) <= f.max_followers
    })
  }

  // Source filter (crawler vs manual)
  if (f.source) {
    list = list.filter((k) => k.source === f.source)
  }

  // Collab status mock: treat KOLs with certain IDs as "collaborated"
  if (f.collab_status === 'yes') {
    list = list.filter((_k, i) => i % 3 === 0) // mock: every 3rd = collaborated
  } else if (f.collab_status === 'no') {
    list = list.filter((_k, i) => i % 3 !== 0)
  }

  // Status filter from URL query (?status=pending / in_progress / completed)
  if (statusFromUrl.value) {
    const s = statusFromUrl.value
    if (s === 'pending') {
      list = list.filter((_k, i) => i % 5 === 0) // mock: ~20% = pending
    } else if (s === 'in_progress') {
      list = list.filter((_k, i) => i % 5 === 1 || i % 5 === 2) // mock: ~40% = in progress
    } else if (s === 'completed') {
      list = list.filter((_k, i) => i % 5 === 3) // mock: ~20% = completed
    }
  }

  return list
})

// === Excel Import ===
const showImportDialog = ref(false)
const importFile = ref<File | null>(null)
const importResults = ref<{ total: number; imported: number; skipped: string[] } | null>(null)
const importing = ref(false)

function downloadTemplate() {
  // Generate CSV template (works as Excel)
  const headers = 'name,platform,handle,platform_url,region,tags,bd_contact,notes'
  const example1 = 'CryptoAlpha,twitter,CryptoAlpha,https://x.com/CryptoAlpha,US,"DeFi,Trading",Alex,Top DeFi KOL'
  const example2 = 'DeFi Daily,twitter,DeFiDaily,https://x.com/DeFiDaily,CN,"DeFi,Analysis",Kevin,Chinese DeFi analyst'
  const example3 =
    'Coin Bureau,youtube,CoinBureau,https://youtube.com/@CoinBureau,US,"Education,Trading",,YouTube crypto education'
  const csv = [headers, example1, example2, example3].join('\n')
  const blob = new Blob(['\uFEFF' + csv], { type: 'text/csv;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = 'kol_import_template.csv'
  a.click()
  URL.revokeObjectURL(url)
}

function onFileChange(e: Event) {
  const input = e.target as HTMLInputElement
  importFile.value = input.files?.[0] || null
}

async function handleImport() {
  if (!importFile.value) return
  importing.value = true
  importResults.value = null

  try {
    const text = await importFile.value.text()
    const lines = text
      .split('\n')
      .map((l) => l.trim())
      .filter((l) => l)
    if (lines.length < 2) {
      ElMessage.error(t('kols.import_empty_file'))
      return
    }

    const headers = lines[0].split(',').map((h) => h.trim().toLowerCase())
    const nameIdx = headers.indexOf('name')
    const platformIdx = headers.indexOf('platform')
    const handleIdx = headers.indexOf('handle')
    const urlIdx = headers.indexOf('platform_url')
    const regionIdx = headers.indexOf('region')
    const tagsIdx = headers.indexOf('tags')
    const bdIdx = headers.indexOf('bd_contact')
    const notesIdx = headers.indexOf('notes')

    if (nameIdx < 0 || handleIdx < 0) {
      ElMessage.error(t('kols.import_missing_cols'))
      return
    }

    // Build existing handles set for dedup
    const existingHandles = new Set<string>()
    for (const kol of kolStore.kols) {
      for (const p of kol.platforms || []) {
        if (p.handle) existingHandles.add(p.handle.toLowerCase())
      }
    }

    let imported = 0
    const skipped: string[] = []

    for (let i = 1; i < lines.length; i++) {
      // Parse CSV line (handle quoted fields with commas)
      const fields = parseCSVLine(lines[i])
      const name = fields[nameIdx]?.trim()
      const handle = fields[handleIdx]?.trim().replace(/^@/, '')
      if (!name || !handle) continue

      // Strict dedup: exact handle match
      if (existingHandles.has(handle.toLowerCase())) {
        skipped.push(`@${handle} (${name})`)
        continue
      }

      const platform = fields[platformIdx]?.trim().toLowerCase() || 'twitter'
      const platformUrl = (urlIdx >= 0 ? fields[urlIdx]?.trim() : '') || ''
      const region = fields[regionIdx]?.trim() || ''
      const tags =
        fields[tagsIdx]
          ?.replace(/"/g, '')
          .split(',')
          .map((t) => t.trim())
          .filter(Boolean) || []
      const bd = fields[bdIdx]?.trim() || ''
      const notes = fields[notesIdx]?.trim() || ''

      try {
        const newKol = await kolStore.createKOL({
          name,
          contact_person: bd,
          region_id: region || undefined,
          tags,
          contact_info: {},
          pricing: {},
          notes,
        })
        await kolStore.addPlatform(newKol.id, { platform, handle, url: platformUrl })
        existingHandles.add(handle.toLowerCase())
        imported++
      } catch {
        skipped.push(`@${handle} (${name}) - error`)
      }
    }

    importResults.value = { total: lines.length - 1, imported, skipped }
    if (imported > 0) {
      ElMessage.success(t('kols.import_success', { n: imported }))
      kolStore.fetchKOLs()
    }
  } catch (err) {
    ElMessage.error(t('kols.import_parse_failed'))
  } finally {
    importing.value = false
  }
}

function parseCSVLine(line: string): string[] {
  const fields: string[] = []
  let current = ''
  let inQuotes = false
  for (const ch of line) {
    if (ch === '"') {
      inQuotes = !inQuotes
      continue
    }
    if (ch === ',' && !inQuotes) {
      fields.push(current)
      current = ''
      continue
    }
    current += ch
  }
  fields.push(current)
  return fields
}

function handleView(id: string) {
  router.push(`/kols/${id}`)
}

function handleEdit(id: string) {
  router.push(`/kols/${id}/edit`)
}

async function handleDelete(id: string) {
  await ElMessageBox.confirm(t('kols.delete_confirm'), t('kols.confirm'), { type: 'warning' })
  try {
    await kolStore.deleteKOL(id)
    ElMessage.success(t('kols.deleted'))
  } catch {
    ElMessage.error(t('kols.delete_failed'))
  }
}

async function handleExport() {
  try {
    await kolStore.exportKOLs()
    ElMessage.success(t('kols.exported'))
  } catch {
    ElMessage.error(t('kols.export_failed'))
  }
}

function formatNumber(num: number | null): string {
  if (num == null) return '-'
  if (num >= 1_000_000) return (num / 1_000_000).toFixed(1) + 'M'
  if (num >= 1_000) return (num / 1_000).toFixed(1) + 'K'
  return String(num)
}

function primaryPlatform(kol: KOL) {
  if (!kol.platforms || kol.platforms.length === 0) return null
  const twitter = kol.platforms.find((p) => p.platform === 'twitter')
  return twitter || kol.platforms[0]
}

function formatDate(dateStr: string | null): string {
  if (!dateStr) return '-'
  const d = new Date(dateStr)
  const now = new Date()
  const diffMs = now.getTime() - d.getTime()
  const diffDays = Math.floor(diffMs / 86400000)
  if (diffDays === 0) return t('kols.today')
  if (diffDays === 1) return t('kols.yesterday')
  if (diffDays < 7) return t('kols.days_ago', { n: diffDays })
  if (diffDays < 30) return t('kols.weeks_ago', { n: Math.floor(diffDays / 7) })
  return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
}

// Pagination
const totalPages = computed(() => Math.ceil(kolStore.total / kolStore.pageSize) || 1)
const pageNumbers = computed(() => {
  const pages: number[] = []
  const total = totalPages.value
  const current = kolStore.page
  const start = Math.max(1, current - 2)
  const end = Math.min(total, current + 2)
  for (let i = start; i <= end; i++) pages.push(i)
  return pages
})

function goPage(p: number) {
  if (p >= 1 && p <= totalPages.value) kolStore.page = p
}
</script>

<template>
  <div class="font-body">
    <!-- Page Header -->
    <div class="flex flex-col md:flex-row md:items-end justify-between gap-3 mb-6">
      <div>
        <h1 class="font-headline text-2xl md:text-3xl font-extrabold text-on-surface tracking-tight">
          {{ t('kols.title') }}
        </h1>
        <p class="mt-1 text-sm text-on-surface-variant">{{ t('kols.subtitle') }}</p>
      </div>
      <div class="flex items-center gap-2">
        <button
          v-if="canExport"
          class="flex items-center gap-2 px-4 py-2.5 rounded-full bg-surface-low text-on-surface-variant text-sm font-medium hover:bg-surface-high transition cursor-pointer"
          @click="handleExport"
        >
          <span class="material-symbols-outlined text-lg">download</span>
          <span class="hidden md:inline">{{ t('kols.export') }}</span>
        </button>
        <button
          v-if="canCreate"
          class="flex items-center gap-2 px-4 py-2.5 rounded-full bg-surface-low text-on-surface-variant text-sm font-medium hover:bg-surface-high transition cursor-pointer"
          @click="showImportDialog = true"
        >
          <span class="material-symbols-outlined text-lg">upload_file</span>
          <span class="hidden md:inline">{{ t('kols.import') }}</span>
        </button>
        <button
          v-if="canCreate"
          class="flex items-center gap-2 px-4 py-2.5 rounded-full bg-gradient-to-r from-primary to-primary-container text-white text-sm font-semibold shadow-lg shadow-primary/20 transition cursor-pointer"
          @click="router.push('/kols/new')"
        >
          <span class="material-symbols-outlined text-lg">add</span>
          {{ t('kols.add') }}
        </button>
      </div>
    </div>

    <!-- Status filter banner (from dashboard click) -->
    <div v-if="statusFromUrl || collabStatusFromUrl" class="flex items-center gap-3 mb-4 px-4 py-3 bg-primary-fixed/40 rounded-xl">
      <span class="material-symbols-outlined text-primary text-lg">filter_alt</span>
      <span class="text-sm text-on-surface font-medium">
        {{ t('kols.filtering')
        }}<span class="font-bold text-primary">{{ collabStatusFromUrl ? (t('status.' + collabStatusFromUrl) || collabStatusFromUrl) : (t('status.' + statusFromUrl) || statusFromUrl) }}</span>
      </span>
      <button
        class="ml-auto flex items-center gap-1 text-xs text-primary hover:text-primary-container transition cursor-pointer"
        @click="clearStatusFilter"
      >
        <span class="material-symbols-outlined text-sm">close</span>
        {{ t('kols.clear_filter') }}
      </button>
    </div>

    <!-- Filter Panel -->
    <KOLFilterPanel :show-region="showRegionFilter" @filter-change="handleFilterChange" @reset="handleFilterReset" />

    <!-- Result count -->
    <div class="flex items-center justify-between mb-3">
      <span class="text-xs text-outline">{{ t('kols.total', { n: kolStore.total }) }}</span>
    </div>

    <!-- Mobile Card View (< md) -->
    <div class="md:hidden space-y-3">
      <div
        v-for="kol in filteredKols"
        :key="'m-' + kol.id"
        class="bg-surface-card rounded-xl p-4 shadow-[0_20px_40px_rgba(77,65,223,0.04)] active:bg-surface-low transition cursor-pointer"
        @click="handleView(kol.id)"
      >
        <div class="flex items-center gap-3">
          <div class="w-11 h-11 rounded-full bg-primary-fixed flex items-center justify-center shrink-0">
            <span class="text-primary font-bold text-sm">{{ kol.name[0] }}</span>
          </div>
          <div class="flex-1 min-w-0">
            <div class="flex items-center gap-1.5 flex-wrap">
              <span class="text-sm font-semibold text-on-surface">{{ kol.name }}</span>
              <span
                v-if="kol.source === 'manual'"
                class="px-1.5 py-0 rounded text-[9px] font-bold uppercase tracking-wider bg-amber-100 text-amber-700"
                >{{ t('kols.source_manual') }}</span
              >
              <span
                v-else
                class="px-1.5 py-0 rounded text-[9px] font-bold uppercase tracking-wider bg-blue-100 text-blue-600"
                >{{ t('kols.source_crawler') }}</span
              >
            </div>
            <div v-if="primaryPlatform(kol)" class="text-xs text-outline mt-0.5">
              @{{ primaryPlatform(kol)?.handle }}
            </div>
          </div>
          <div class="text-right shrink-0">
            <div class="text-sm font-bold text-on-surface">
              {{ formatNumber(primaryPlatform(kol)?.followers ?? null) }}
            </div>
            <span
              v-if="primaryPlatform(kol)"
              class="inline-block px-2 py-0.5 rounded-full bg-surface-low text-[10px] font-medium text-on-surface-variant mt-0.5"
            >
              {{ primaryPlatform(kol)?.platform }}
            </span>
          </div>
        </div>
        <div v-if="kol.tags && kol.tags.length" class="flex gap-1 flex-wrap mt-2.5">
          <span
            v-for="tag in (kol.tags || []).slice(0, 3)"
            :key="tag"
            class="px-2 py-0.5 rounded-full bg-primary-fixed/60 text-primary text-[10px] font-medium"
          >
            {{ tag }}
          </span>
          <span
            v-if="kol.tags.length > 3"
            class="px-2 py-0.5 rounded-full bg-surface-low text-outline text-[10px] font-medium"
          >
            +{{ kol.tags.length - 3 }}
          </span>
        </div>
      </div>

      <!-- Empty State (mobile) -->
      <div v-if="filteredKols.length === 0 && !kolStore.loading" class="px-6 py-16 text-center">
        <span class="material-symbols-outlined text-5xl text-outline-variant">search_off</span>
        <p class="mt-2 text-sm text-outline">{{ t('kols.empty') }}</p>
      </div>
    </div>

    <!-- Desktop Table Card (md+) -->
    <div class="hidden md:block bg-surface-card rounded-3xl shadow-[0_20px_40px_rgba(77,65,223,0.04)] overflow-hidden">
      <div class="overflow-x-auto">
        <table class="w-full">
          <thead>
            <tr class="text-left">
              <th class="px-6 py-4 text-[10px] font-semibold uppercase tracking-wider text-outline">
                {{ t('kols.col_kol') }}
              </th>
              <th class="px-4 py-4 text-[10px] font-semibold uppercase tracking-wider text-outline">
                {{ t('kols.col_platform') }}
              </th>
              <th class="px-4 py-4 text-[10px] font-semibold uppercase tracking-wider text-outline">
                {{ t('kols.col_followers') }}
              </th>
              <th class="px-4 py-4 text-[10px] font-semibold uppercase tracking-wider text-outline">
                {{ t('kols.col_7d') }}
              </th>
              <th class="px-4 py-4 text-[10px] font-semibold uppercase tracking-wider text-outline">
                {{ t('kols.col_last_post') }}
              </th>
              <th class="px-4 py-4 text-[10px] font-semibold uppercase tracking-wider text-outline">
                {{ t('kols.col_tags') }}
              </th>
              <th class="px-4 py-4 text-[10px] font-semibold uppercase tracking-wider text-outline">
                {{ t('kols.col_status') }}
              </th>
              <th class="px-4 py-4 text-[10px] font-semibold uppercase tracking-wider text-outline">
                {{ t('kols.col_bd') }}
              </th>
              <th class="px-4 py-4 text-[10px] font-semibold uppercase tracking-wider text-outline">
                {{ t('kols.col_created_at') }}
              </th>
              <th class="px-4 py-4 text-[10px] font-semibold uppercase tracking-wider text-outline">
                {{ t('kols.col_actions') }}
              </th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="kol in filteredKols"
              :key="kol.id"
              class="hover:bg-surface-low transition cursor-pointer group"
              @click="handleView(kol.id)"
            >
              <!-- KOL Name + Handle -->
              <td class="px-6 py-4">
                <div class="flex items-center gap-3">
                  <div class="w-9 h-9 rounded-full bg-primary-fixed flex items-center justify-center shrink-0">
                    <span class="text-primary font-bold text-xs">{{ kol.name[0] }}</span>
                  </div>
                  <div>
                    <div class="flex items-center gap-1.5">
                      <span class="text-sm font-semibold text-on-surface">{{ kol.name }}</span>
                      <span
                        v-if="kol.source === 'manual'"
                        class="px-1.5 py-0 rounded text-[9px] font-bold uppercase tracking-wider bg-amber-100 text-amber-700"
                        >{{ t('kols.source_manual') }}</span
                      >
                      <span
                        v-else
                        class="px-1.5 py-0 rounded text-[9px] font-bold uppercase tracking-wider bg-blue-100 text-blue-600"
                        >{{ t('kols.source_crawler') }}</span
                      >
                    </div>
                    <div v-if="primaryPlatform(kol)" class="text-xs text-outline mt-0.5">
                      @{{ primaryPlatform(kol)?.handle }}
                    </div>
                  </div>
                </div>
              </td>

              <!-- Platform -->
              <td class="px-4 py-4">
                <span
                  v-if="primaryPlatform(kol)"
                  class="inline-block px-2.5 py-0.5 rounded-full bg-surface-low text-xs font-medium text-on-surface-variant"
                >
                  {{ primaryPlatform(kol)?.platform }}
                </span>
                <span v-else class="text-xs text-outline">-</span>
              </td>

              <!-- Followers -->
              <td class="px-4 py-4">
                <span class="text-sm font-bold text-on-surface">
                  {{ formatNumber(primaryPlatform(kol)?.followers ?? null) }}
                </span>
              </td>

              <!-- 7d Data -->
              <td class="px-4 py-4">
                <div class="text-xs text-on-surface-variant space-y-0.5">
                  <div>
                    {{ t('kols.views') }}
                    {{ formatNumber(primaryPlatform(kol)?.avg_views_7d ?? null) }}
                  </div>
                  <div>
                    {{ t('kols.likes') }}
                    {{ formatNumber(primaryPlatform(kol)?.avg_likes_7d ?? null) }}
                  </div>
                </div>
              </td>

              <!-- Last Post -->
              <td class="px-4 py-4">
                <span class="text-xs text-on-surface-variant">
                  {{ formatDate(primaryPlatform(kol)?.last_post_time ?? null) }}
                </span>
              </td>

              <!-- Tags -->
              <td class="px-4 py-4" @click.stop>
                <div class="flex gap-1 flex-wrap">
                  <span
                    v-for="tag in (kol.tags || []).slice(0, 2)"
                    :key="tag"
                    class="px-2 py-0.5 rounded-full bg-primary-fixed/60 text-primary text-[11px] font-medium"
                  >
                    {{ tag }}
                  </span>
                  <span
                    v-if="kol.tags && kol.tags.length > 2"
                    class="px-2 py-0.5 rounded-full bg-surface-low text-outline text-[11px] font-medium"
                  >
                    +{{ kol.tags.length - 2 }}
                  </span>
                </div>
              </td>

              <!-- Status -->
              <td class="px-4 py-4">
                <StatusBadge v-if="kol.latest_collab_status" :status="kol.latest_collab_status" />
                <span v-else class="text-xs text-outline">-</span>
              </td>

              <!-- BD -->
              <td class="px-4 py-4">
                <span class="text-xs text-on-surface-variant">{{ kol.contact_person || '-' }}</span>
              </td>

              <!-- Added -->
              <td class="px-4 py-4">
                <span class="text-xs text-on-surface-variant">{{ formatDate(kol.created_at) }}</span>
              </td>

              <!-- Actions -->
              <td class="px-4 py-4" @click.stop>
                <div class="flex items-center gap-1 opacity-0 group-hover:opacity-100 transition">
                  <button
                    class="p-1.5 rounded-lg hover:bg-surface-low transition cursor-pointer"
                    title="View"
                    @click="handleView(kol.id)"
                  >
                    <span class="material-symbols-outlined text-lg text-on-surface-variant">visibility</span>
                  </button>
                  <button
                    v-if="canEdit"
                    class="p-1.5 rounded-lg hover:bg-surface-low transition cursor-pointer"
                    title="Edit"
                    @click="handleEdit(kol.id)"
                  >
                    <span class="material-symbols-outlined text-lg text-on-surface-variant">edit</span>
                  </button>
                  <button
                    v-if="canDelete"
                    class="p-1.5 rounded-lg hover:bg-red-50 transition cursor-pointer"
                    title="Delete"
                    @click="handleDelete(kol.id)"
                  >
                    <span class="material-symbols-outlined text-lg text-error">delete</span>
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Empty State -->
      <div v-if="filteredKols.length === 0 && !kolStore.loading" class="px-6 py-16 text-center">
        <span class="material-symbols-outlined text-5xl text-outline-variant">search_off</span>
        <p class="mt-2 text-sm text-outline">{{ t('kols.empty') }}</p>
      </div>

      <!-- Pagination -->
      <div
        v-if="kolStore.total > kolStore.pageSize"
        class="flex items-center justify-between px-6 py-4 border-t border-outline-variant/20"
      >
        <div class="text-xs text-outline">{{ kolStore.total }} {{ t('kols.records') }}</div>
        <div class="flex items-center gap-1">
          <button
            :disabled="kolStore.page <= 1"
            class="w-8 h-8 rounded-lg flex items-center justify-center text-sm hover:bg-surface-low disabled:opacity-30 transition cursor-pointer disabled:cursor-default"
            @click="goPage(kolStore.page - 1)"
          >
            <span class="material-symbols-outlined text-lg">chevron_left</span>
          </button>
          <button
            v-for="p in pageNumbers"
            :key="p"
            :class="[
              'w-8 h-8 rounded-lg flex items-center justify-center text-sm font-medium transition cursor-pointer',
              p === kolStore.page
                ? 'bg-primary text-white shadow-md shadow-primary/20'
                : 'text-on-surface-variant hover:bg-surface-low',
            ]"
            @click="goPage(p)"
          >
            {{ p }}
          </button>
          <button
            :disabled="kolStore.page >= totalPages"
            class="w-8 h-8 rounded-lg flex items-center justify-center text-sm hover:bg-surface-low disabled:opacity-30 transition cursor-pointer disabled:cursor-default"
            @click="goPage(kolStore.page + 1)"
          >
            <span class="material-symbols-outlined text-lg">chevron_right</span>
          </button>
        </div>
      </div>
    </div>

    <!-- Global Reach Map Placeholder (hidden on mobile) -->
    <div
      class="hidden md:block mt-8 bg-surface-card rounded-3xl shadow-[0_20px_40px_rgba(77,65,223,0.04)] overflow-hidden"
    >
      <div class="px-6 py-5">
        <h2 class="font-headline text-lg font-bold text-on-surface">{{ t('kols.map_title') }}</h2>
        <p class="text-xs text-on-surface-variant mt-0.5">{{ t('kols.map_subtitle') }}</p>
      </div>
      <div class="relative h-52 bg-slate-50 mx-6 mb-6 rounded-2xl flex items-center justify-center overflow-hidden">
        <!-- Stylized placeholder dots -->
        <div class="absolute inset-0">
          <div class="absolute w-3 h-3 rounded-full bg-primary/40 top-[30%] left-[20%]"></div>
          <div class="absolute w-4 h-4 rounded-full bg-primary/60 top-[25%] left-[48%]"></div>
          <div class="absolute w-2.5 h-2.5 rounded-full bg-secondary/50 top-[40%] left-[72%]"></div>
          <div class="absolute w-3.5 h-3.5 rounded-full bg-tertiary/50 top-[50%] left-[55%]"></div>
          <div class="absolute w-2 h-2 rounded-full bg-primary/30 top-[60%] left-[30%]"></div>
          <div class="absolute w-3 h-3 rounded-full bg-secondary/40 top-[35%] left-[82%]"></div>
          <div class="absolute w-2.5 h-2.5 rounded-full bg-primary/50 top-[55%] left-[15%]"></div>
        </div>
        <span class="text-outline text-sm z-10">{{ t('kols.map_coming_soon') }}</span>
      </div>
    </div>

    <!-- Import Dialog -->
    <el-dialog v-model="showImportDialog" :title="t('kols.import_title')" width="560px" destroy-on-close>
      <div class="space-y-5 font-body">
        <!-- Step 1: Download template -->
        <div class="bg-surface-low rounded-xl p-4">
          <div class="flex items-center justify-between">
            <div>
              <div class="text-sm font-semibold text-on-surface">{{ t('kols.import_step1') }}</div>
              <div class="text-xs text-outline mt-0.5">{{ t('kols.import_step1_desc') }}</div>
            </div>
            <button
              class="flex items-center gap-1.5 px-4 py-2 rounded-lg bg-primary text-white text-sm font-medium cursor-pointer"
              @click="downloadTemplate"
            >
              <span class="material-symbols-outlined text-lg">download</span>
              {{ t('kols.import_download') }}
            </button>
          </div>
        </div>

        <!-- Step 2: Upload file -->
        <div class="bg-surface-low rounded-xl p-4">
          <div class="text-sm font-semibold text-on-surface mb-2">{{ t('kols.import_step2') }}</div>
          <div class="text-xs text-outline mb-3">{{ t('kols.import_step2_desc') }}</div>
          <input
            type="file"
            accept=".csv,.xlsx,.xls"
            class="block w-full text-sm text-on-surface-variant file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-medium file:bg-primary file:text-white hover:file:bg-primary-container file:cursor-pointer"
            @change="onFileChange"
          />
        </div>

        <!-- Results -->
        <div v-if="importResults" class="bg-surface-low rounded-xl p-4">
          <div class="text-sm font-semibold text-on-surface mb-2">{{ t('kols.import_results') }}</div>
          <div class="grid grid-cols-3 gap-3 text-center mb-3">
            <div>
              <div class="text-lg font-bold text-on-surface">{{ importResults.total }}</div>
              <div class="text-[10px] text-outline uppercase">{{ t('kols.import_total') }}</div>
            </div>
            <div>
              <div class="text-lg font-bold text-emerald-600">{{ importResults.imported }}</div>
              <div class="text-[10px] text-outline uppercase">{{ t('kols.import_imported') }}</div>
            </div>
            <div>
              <div class="text-lg font-bold text-amber-600">{{ importResults.skipped.length }}</div>
              <div class="text-[10px] text-outline uppercase">{{ t('kols.import_skipped') }}</div>
            </div>
          </div>
          <div v-if="importResults.skipped.length" class="max-h-32 overflow-y-auto">
            <div v-for="s in importResults.skipped" :key="s" class="text-xs text-amber-600 py-0.5">{{ s }}</div>
          </div>
        </div>
      </div>

      <template #footer>
        <div class="flex justify-end gap-3">
          <button
            class="px-5 py-2 rounded-lg bg-surface-low text-sm text-on-surface-variant font-medium hover:bg-surface-high transition cursor-pointer"
            @click="showImportDialog = false"
          >
            {{ t('kols.import_close') }}
          </button>
          <button
            :disabled="!importFile || importing"
            class="px-5 py-2 rounded-lg bg-primary text-white text-sm font-semibold hover:bg-primary-container transition cursor-pointer disabled:opacity-50"
            @click="handleImport"
          >
            {{ importing ? t('kols.import_importing') : t('kols.import_start') }}
          </button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>
