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
import client from '@/api/client'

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
const importResults = ref<{ total: number; created: number; updated: number; skipped: string[] } | null>(null)
const importing = ref(false)
const importStep = ref<'upload' | 'preview' | 'done'>('upload')
const previewRows = ref<Record<string, string>[]>([])
const previewHeaders = ref<string[]>([])

function downloadTemplate() {
  const headers =
    'name,platform,handle,platform_url,region,tags,bd_contact,bd_type,notes,current_status'
  const desc =
    '# name: KOL名称(必填)\n# platform: 平台 twitter/youtube/telegram/instagram/tiktok\n# handle: 平台账号(必填)\n# platform_url: 平台链接\n# region: 区域代码 CN/US/EU/JP/SA/IDN/VN/CIS/TR/PK/AF/ZA/FR/DE/OC/AR/BR/Other\n# tags: 标签(逗号分隔) Swap/Meme/RWA/Card/Future/Earn/DeFi/NFT/Trading/AI/Gaming\n# bd_contact: BD负责人名字(必填)\n# bd_type: BD类型 payfi_bd/trading_bd\n# notes: 备注\n# current_status: 跟进状态 yet_assigned_bd/assigned_bd/contacted/responded/confirmed/whitelisted/rejected\n'
  const example1 =
    'CryptoAlpha,twitter,CryptoAlpha,https://x.com/CryptoAlpha,CN,"Swap,DeFi",Alex,payfi_bd,Top DeFi KOL,contacted'
  const example2 =
    '币圈老王,telegram,wangcrypto,,CN,"Meme,Trading",张三,payfi_bd,活跃社区,responded'
  const csv = [desc, headers, example1, example2].join('\n')
  const blob = new Blob(['\uFEFF' + csv], { type: 'text/csv;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = 'kol_import_template.csv'
  a.click()
  URL.revokeObjectURL(url)
}

function resetImportDialog() {
  importStep.value = 'upload'
  importFile.value = null
  importResults.value = null
  previewRows.value = []
  previewHeaders.value = []
}

function onFileChange(e: Event) {
  const input = e.target as HTMLInputElement
  importFile.value = input.files?.[0] || null
  if (importFile.value) {
    parsePreview()
  }
}

async function parsePreview() {
  if (!importFile.value) return
  try {
    const text = await importFile.value.text()
    const lines = text
      .split('\n')
      .map((l) => l.trim())
      .filter((l) => l && !l.startsWith('#'))
    if (lines.length < 2) {
      ElMessage.error(t('kols.import_empty_file'))
      return
    }
    const hdrs = lines[0].split(',').map((h) => h.trim().toLowerCase().replace(/^\uFEFF/, ''))
    previewHeaders.value = hdrs
    const rows: Record<string, string>[] = []
    for (let i = 1; i < lines.length && i <= 50; i++) {
      const fields = parseCSVLine(lines[i])
      const row: Record<string, string> = {}
      hdrs.forEach((h, idx) => {
        row[h] = fields[idx]?.trim() || ''
      })
      if (row.name) rows.push(row)
    }
    previewRows.value = rows
    importStep.value = 'preview'
  } catch {
    ElMessage.error(t('kols.import_parse_failed'))
  }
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
      .filter((l) => l && !l.startsWith('#'))
    if (lines.length < 2) {
      ElMessage.error(t('kols.import_empty_file'))
      return
    }

    const headers = lines[0].split(',').map((h) => h.trim().toLowerCase().replace(/^\uFEFF/, ''))
    const nameIdx = headers.indexOf('name')
    const platformIdx = headers.indexOf('platform')
    const handleIdx = headers.indexOf('handle')
    const urlIdx = headers.indexOf('platform_url')
    const regionIdx = headers.indexOf('region')
    const tagsIdx = headers.indexOf('tags')
    const bdIdx = headers.indexOf('bd_contact')
    const notesIdx = headers.indexOf('notes')
    const statusIdx = headers.indexOf('current_status')

    if (nameIdx < 0) {
      ElMessage.error(t('kols.import_missing_cols'))
      return
    }

    // Load regions for code→ID mapping
    let regionMap: Record<string, string> = {}
    try {
      const { data } = await client.get('/regions')
      if (Array.isArray(data)) {
        for (const r of data) {
          regionMap[r.code.toUpperCase()] = r.id
        }
      }
    } catch {
      // continue without region mapping
    }

    // Build existing KOL name→id map for upsert
    const existingKolMap: Record<string, { id: string; platforms: string[] }> = {}
    try {
      let page = 1
      while (true) {
        const { data } = await client.get(`/kols?page=${page}&page_size=100`)
        for (const k of data.items || []) {
          const handles = (k.platforms || []).map((p: any) => (p.handle || '').toLowerCase())
          existingKolMap[k.name] = { id: k.id, platforms: handles }
        }
        if (page * 100 >= (data.total || 0)) break
        page++
      }
    } catch {
      // continue — will create all as new
    }

    let created = 0
    let updated = 0
    const skipped: string[] = []

    for (let i = 1; i < lines.length; i++) {
      const fields = parseCSVLine(lines[i])
      const name = fields[nameIdx]?.trim()
      if (!name) continue

      const handle = handleIdx >= 0 ? fields[handleIdx]?.trim().replace(/^@/, '') : ''
      const platform = platformIdx >= 0 ? fields[platformIdx]?.trim().toLowerCase() || 'twitter' : 'twitter'
      const platformUrl = urlIdx >= 0 ? fields[urlIdx]?.trim() || '' : ''
      const regionCode = regionIdx >= 0 ? fields[regionIdx]?.trim().toUpperCase() || '' : ''
      const regionId = regionMap[regionCode] || ''
      const tags =
        tagsIdx >= 0
          ? fields[tagsIdx]
              ?.replace(/"/g, '')
              .split(',')
              .map((t) => t.trim())
              .filter(Boolean) || []
          : []
      const bd = bdIdx >= 0 ? fields[bdIdx]?.trim() || '' : ''
      const notes = notesIdx >= 0 ? fields[notesIdx]?.trim() || '' : ''
      const status = statusIdx >= 0 ? fields[statusIdx]?.trim() || '' : ''

      const existing = existingKolMap[name]

      try {
        if (existing) {
          // --- UPDATE existing KOL ---
          const updatePayload: Record<string, any> = {}
          if (bd) updatePayload.contact_person = bd
          if (regionId) updatePayload.region_id = regionId
          if (tags.length) updatePayload.tags = tags
          if (notes) updatePayload.notes = notes
          if (Object.keys(updatePayload).length) {
            await client.patch(`/kols/${existing.id}`, updatePayload)
          }
          // Add platform if handle provided and not already present
          if (handle && !existing.platforms.includes(handle.toLowerCase())) {
            await kolStore.addPlatform(existing.id, { platform, handle, url: platformUrl })
            existing.platforms.push(handle.toLowerCase())
          }
          // Update status if provided
          if (status) {
            try {
              await client.post(`/kols/${existing.id}/follow-up-status`, { status })
            } catch { /* best-effort */ }
          }
          updated++
        } else {
          // --- CREATE new KOL ---
          const newKol = await kolStore.createKOL({
            name,
            contact_person: bd,
            region_id: regionId || undefined,
            tags,
            contact_info: {},
            pricing: {},
            notes,
          })
          if (handle) {
            await kolStore.addPlatform(newKol.id, { platform, handle, url: platformUrl })
          }
          if (status && newKol.id) {
            try {
              await client.post(`/kols/${newKol.id}/follow-up-status`, { status })
            } catch { /* best-effort */ }
          }
          // Add to map so subsequent rows with same name also match
          existingKolMap[name] = { id: newKol.id, platforms: handle ? [handle.toLowerCase()] : [] }
          created++
        }
      } catch {
        skipped.push(`${name} ${handle ? '@' + handle : ''} - error`)
      }
    }

    importResults.value = { total: lines.length - 1, created, updated, skipped }
    importStep.value = 'done'
    if (created > 0 || updated > 0) {
      ElMessage.success(t('kols.import_upsert_success', { created, updated }))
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

    <!-- Import Dialog -->
    <el-dialog v-model="showImportDialog" :title="t('kols.import_title')" width="800px" destroy-on-close @close="resetImportDialog">
      <div class="space-y-5 font-body">
        <!-- Step indicator -->
        <div class="flex items-center gap-3 mb-2">
          <div :class="['flex items-center gap-1.5 text-sm font-medium', importStep === 'upload' ? 'text-primary' : 'text-outline']">
            <span class="w-6 h-6 rounded-full bg-primary text-white text-xs flex items-center justify-center font-bold">1</span>
            {{ t('kols.import_step_upload') }}
          </div>
          <span class="material-symbols-outlined text-outline text-sm">chevron_right</span>
          <div :class="['flex items-center gap-1.5 text-sm font-medium', importStep === 'preview' ? 'text-primary' : 'text-outline']">
            <span :class="['w-6 h-6 rounded-full text-xs flex items-center justify-center font-bold', importStep === 'preview' || importStep === 'done' ? 'bg-primary text-white' : 'bg-surface-low text-outline']">2</span>
            {{ t('kols.import_step_preview') }}
          </div>
          <span class="material-symbols-outlined text-outline text-sm">chevron_right</span>
          <div :class="['flex items-center gap-1.5 text-sm font-medium', importStep === 'done' ? 'text-primary' : 'text-outline']">
            <span :class="['w-6 h-6 rounded-full text-xs flex items-center justify-center font-bold', importStep === 'done' ? 'bg-primary text-white' : 'bg-surface-low text-outline']">3</span>
            {{ t('kols.import_step_result') }}
          </div>
        </div>

        <!-- Step 1: Upload -->
        <div v-if="importStep === 'upload'">
          <div class="bg-surface-low rounded-xl p-4 mb-4">
            <div class="flex items-center justify-between">
              <div>
                <div class="text-sm font-semibold text-on-surface">{{ t('kols.import_step1') }}</div>
                <div class="text-xs text-outline mt-0.5">{{ t('kols.import_template_desc') }}</div>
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
          <!-- Template field description -->
          <div class="bg-stone-50 rounded-xl p-4 mb-4 text-xs text-on-surface-variant space-y-1">
            <div class="font-semibold text-on-surface text-sm mb-2">{{ t('kols.import_fields') }}</div>
            <div><strong>name</strong> — {{ t('kols.import_field_name') }} <span class="text-error">*</span></div>
            <div><strong>platform</strong> — twitter / youtube / telegram / instagram / tiktok</div>
            <div><strong>handle</strong> — {{ t('kols.import_field_handle') }}</div>
            <div><strong>region</strong> — {{ t('kols.import_field_region') }} <span class="text-error">*</span></div>
            <div><strong>bd_contact</strong> — {{ t('kols.import_field_bd') }} <span class="text-error">*</span></div>
            <div><strong>bd_type</strong> — payfi_bd / trading_bd</div>
            <div><strong>tags</strong> — {{ t('kols.import_field_tags') }}</div>
            <div><strong>current_status</strong> — {{ t('kols.import_field_status') }}</div>
            <div><strong>notes</strong> — {{ t('kols.import_field_notes') }}</div>
          </div>
          <div class="bg-surface-low rounded-xl p-4">
            <div class="text-sm font-semibold text-on-surface mb-2">{{ t('kols.import_step2') }}</div>
            <input
              type="file"
              accept=".csv,.xlsx,.xls"
              class="block w-full text-sm text-on-surface-variant file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-medium file:bg-primary file:text-white hover:file:bg-primary-container file:cursor-pointer"
              @change="onFileChange"
            />
          </div>
        </div>

        <!-- Step 2: Preview -->
        <div v-if="importStep === 'preview'">
          <div class="flex items-center justify-between mb-3">
            <div class="text-sm text-on-surface">
              {{ t('kols.import_preview_count', { n: previewRows.length }) }}
            </div>
            <button class="text-xs text-primary cursor-pointer" @click="importStep = 'upload'">
              {{ t('kols.import_reupload') }}
            </button>
          </div>
          <div class="overflow-x-auto max-h-[400px] overflow-y-auto rounded-xl border border-outline-variant/20">
            <table class="w-full text-xs">
              <thead class="sticky top-0 bg-surface-low">
                <tr>
                  <th class="px-3 py-2 text-left font-bold text-outline uppercase tracking-wider">#</th>
                  <th v-for="h in previewHeaders.slice(0, 8)" :key="h" class="px-3 py-2 text-left font-bold text-outline uppercase tracking-wider whitespace-nowrap">
                    {{ h }}
                  </th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(row, idx) in previewRows" :key="idx" class="border-t border-outline-variant/10 hover:bg-surface-low">
                  <td class="px-3 py-2 text-outline">{{ idx + 1 }}</td>
                  <td v-for="h in previewHeaders.slice(0, 8)" :key="h" class="px-3 py-2 text-on-surface-variant max-w-[150px] truncate">
                    {{ row[h] || '-' }}
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <!-- Step 3: Results -->
        <div v-if="importStep === 'done' && importResults">
          <div class="grid grid-cols-4 gap-3 text-center mb-4">
            <div class="bg-surface-low rounded-xl p-4">
              <div class="text-2xl font-bold text-on-surface">{{ importResults.total }}</div>
              <div class="text-xs text-outline uppercase mt-1">{{ t('kols.import_total') }}</div>
            </div>
            <div class="bg-emerald-50 rounded-xl p-4">
              <div class="text-2xl font-bold text-emerald-600">{{ importResults.created }}</div>
              <div class="text-xs text-outline uppercase mt-1">{{ t('kols.import_created') }}</div>
            </div>
            <div class="bg-blue-50 rounded-xl p-4">
              <div class="text-2xl font-bold text-blue-600">{{ importResults.updated }}</div>
              <div class="text-xs text-outline uppercase mt-1">{{ t('kols.import_updated') }}</div>
            </div>
            <div class="bg-amber-50 rounded-xl p-4">
              <div class="text-2xl font-bold text-amber-600">{{ importResults.skipped.length }}</div>
              <div class="text-xs text-outline uppercase mt-1">{{ t('kols.import_skipped') }}</div>
            </div>
          </div>
          <div v-if="importResults.skipped.length" class="bg-surface-low rounded-xl p-4 max-h-32 overflow-y-auto">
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
            {{ importStep === 'done' ? t('kols.import_close') : t('form.cancel') }}
          </button>
          <button
            v-if="importStep === 'preview'"
            :disabled="importing || previewRows.length === 0"
            class="px-5 py-2 rounded-lg bg-primary text-white text-sm font-semibold hover:bg-primary-container transition cursor-pointer disabled:opacity-50"
            @click="handleImport"
          >
            {{ importing ? t('kols.import_importing') : t('kols.import_confirm', { n: previewRows.length }) }}
          </button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>
