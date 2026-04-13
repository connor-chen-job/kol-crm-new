<script setup lang="ts">
import { reactive, ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useKOLStore } from '@/stores/kol'
import { useAuthStore } from '@/stores/auth'
import { UserRole } from '@/types/user'
import client from '@/api/client'
import { useI18n } from '@/i18n'
import type { FormInstance } from 'element-plus'
import { ElMessage } from 'element-plus'

const { t, locale } = useI18n()
const route = useRoute()
const router = useRouter()
const kolStore = useKOLStore()
const authStore = useAuthStore()
const canSeeContact = computed(() =>
  authStore.user?.role === UserRole.ADMIN || authStore.user?.role === UserRole.REGIONAL_MANAGER,
)
const formRef = ref<HTMLFormElement>()
const loading = ref(false)
const submitting = ref(false)

const isEdit = computed(() => !!route.params.id)
const kolId = computed(() => route.params.id as string)

const form = reactive({
  name: '',
  contact_person: '',
  region_id: '',
  tags: [] as string[],
  notes: '',
  referral_code: '',
  contact_info_telegram: '',
  contact_info_email: '',
})

const platformEntries = ref<{ platform: string; handle: string; url: string }[]>([])
const existingPlatforms = ref<{ id: string; platform: string; handle: string; url: string }[]>([])
const contactMasked = ref(false)

// Strict dedup: exact handle match
const dupWarning = ref('')
const dupMatches = ref<string[]>([])
const dupBlocked = ref(false)

function checkDuplicateHandles() {
  if (isEdit.value) {
    dupWarning.value = ''
    dupBlocked.value = false
    return
  }
  const matches: string[] = []
  for (const entry of platformEntries.value) {
    if (!entry.handle.trim()) continue
    const handle = entry.handle.trim().replace(/^@/, '')
    const found = kolStore.kols.filter((k) =>
      (k.platforms || []).some((p) => p.handle?.toLowerCase() === handle.toLowerCase()),
    )
    for (const k of found) {
      matches.push(`${k.name} (@${k.platforms?.[0]?.handle})`)
    }
  }
  if (matches.length > 0) {
    dupMatches.value = [...new Set(matches)].slice(0, 5)
    dupWarning.value = t('form.dup_warning')
    dupBlocked.value = true
  } else {
    dupWarning.value = ''
    dupMatches.value = []
    dupBlocked.value = false
  }
}

// Watch handle changes for dedup
watch(platformEntries, checkDuplicateHandles, { deep: true })

// No el-form rules — using manual validation in handleSubmit

// Fetch regions from API — must be loaded before form is usable (no hardcoded fallback,
// otherwise we'd send invalid string region_ids that fail backend UUID validation)
const regionOptions = ref<{ label: string; value: string }[]>([])
const regionsLoading = ref(true)

async function loadRegions() {
  try {
    const { data } = await client.get('/regions')
    if (Array.isArray(data)) {
      regionOptions.value = data.map((r: any) => ({
        label: `${r.code} - ${r.name}`,
        value: r.id,
      }))
    }
  } finally {
    regionsLoading.value = false
  }
}

// BD search — call /users/bd-search; managers see all, BDs see only themselves
const bdOptions = ref<{ label: string; value: string }[]>([])

async function loadBDs() {
  try {
    const { data } = await client.get('/users/bd-search')
    if (Array.isArray(data)) {
      bdOptions.value = data.map((u: any) => ({
        label: `${u.full_name} (${u.email})`,
        value: u.full_name,
      }))
    }
  } catch {
    bdOptions.value = []
  }
}

const productTags = ['Swap', 'Meme', 'RWA', 'Card', 'Future', 'Earn', 'US Stocks', 'QR Payment', 'Predictive Market']
const cryptoTags = ['DeFi', 'NFT', 'Trading', 'AI', 'Gaming', 'Infrastructure', 'Analysis', 'VC']

const platformOptions = ['Twitter', 'YouTube', 'Telegram', 'Discord', 'Instagram', 'TikTok']

onMounted(async () => {
  await loadRegions()
  await loadBDs()
  if (kolStore.kols.length === 0) await kolStore.fetchKOLs()
  if (isEdit.value) {
    loading.value = true
    try {
      const kol = await kolStore.fetchKOL(kolId.value)
      if (kol) {
        form.name = kol.name
        form.contact_person = kol.contact_person || ''
        form.region_id = kol.region_id || ''
        form.tags = [...(kol.tags || [])]
        form.notes = kol.notes || ''
        form.referral_code = kol.contact_info?.referral_code || ''
        const tg = kol.contact_info?.telegram || ''
        const em = kol.contact_info?.email || ''
        // Only mask for non-admin users when API returns masked data
        contactMasked.value = !canSeeContact.value && (tg === '******' || em === '******')
        form.contact_info_telegram = tg === '******' ? '' : tg
        form.contact_info_email = em === '******' ? '' : em
        // Load existing platforms
        existingPlatforms.value = (kol.platforms || []).map((p: any) => ({
          id: p.id,
          platform: p.platform,
          handle: p.handle || '',
          url: p.url || '',
        }))
      }
    } finally {
      loading.value = false
    }
  }
})

function addPlatformEntry() {
  platformEntries.value.push({ platform: '', handle: '', url: '' })
}
function removePlatformEntry(i: number) {
  platformEntries.value.splice(i, 1)
}
async function removeExistingPlatform(platformId: string) {
  try {
    await client.delete(`/kols/${kolId.value}/platforms/${platformId}`)
    existingPlatforms.value = existingPlatforms.value.filter((p) => p.id !== platformId)
    ElMessage.success(t('form.platform_removed'))
  } catch {
    ElMessage.error(t('form.operation_failed'))
  }
}

function toggleTag(tag: string) {
  const idx = form.tags.indexOf(tag)
  if (idx >= 0) form.tags.splice(idx, 1)
  else form.tags.push(tag)
}

async function handleSubmit() {
  if (!form.name.trim()) {
    ElMessage.error(t('form.name_required'))
    return
  }
  if (!form.contact_person) {
    ElMessage.error(t('form.bd_required'))
    return
  }
  if (!form.region_id) {
    ElMessage.error(t('form.region_required'))
    return
  }
  if (form.tags.length === 0) {
    ElMessage.error(t('form.tags_required'))
    return
  }
  if (!isEdit.value && platformEntries.value.filter((p) => p.platform && p.handle.trim()).length === 0) {
    ElMessage.error(t('form.platform_required'))
    return
  }
  if (dupBlocked.value) {
    ElMessage.error(t('form.dup_blocked'))
    return
  }

  const contactInfo: Record<string, string> = {}
  if (form.referral_code) contactInfo.referral_code = form.referral_code
  // Only send telegram/email if user can see them (not masked) or if newly entered
  if (form.contact_info_telegram) contactInfo.telegram = form.contact_info_telegram
  if (form.contact_info_email) contactInfo.email = form.contact_info_email

  submitting.value = true
  try {
    if (isEdit.value) {
      const updatePayload: Record<string, any> = {
        name: form.name.trim(),
        contact_person: form.contact_person || '',
        region_id: form.region_id,
        tags: form.tags,
        pricing: {},
        notes: form.notes || '',
      }
      // If contact fields are masked, don't send contact_info (preserve existing data)
      if (!contactMasked.value || Object.keys(contactInfo).length > 0) {
        updatePayload.contact_info = contactInfo
      }
      await kolStore.updateKOL(kolId.value, updatePayload)
      // Add new platforms in edit mode
      for (const p of platformEntries.value) {
        if (p.platform && p.handle.trim()) {
          try {
            await kolStore.addPlatform(kolId.value, {
              platform: p.platform,
              handle: p.handle.trim().replace(/^@/, ''),
              url: p.url || undefined,
            })
          } catch (e: any) {
            const detail = e?.response?.data?.detail
            const errMsg =
              typeof detail === 'string'
                ? detail
                : Array.isArray(detail)
                  ? detail.map((d: any) => d.msg).join(', ')
                  : 'Unknown error'
            ElMessage.warning({ message: `Platform @${p.handle}: ${errMsg}`, duration: 5000 })
          }
        }
      }
      ElMessage.success(t('form.updated'))
      router.push(`/kols/${kolId.value}`)
    } else {
      const newKol = await kolStore.createKOL({
        name: form.name.trim(),
        contact_person: form.contact_person || '',
        region_id: form.region_id,
        tags: form.tags,
        contact_info: contactInfo,
        pricing: {},
        notes: form.notes || '',
      })
      // Add platforms one by one
      for (const p of platformEntries.value) {
        if (p.platform && p.handle.trim()) {
          try {
            await kolStore.addPlatform(newKol.id, {
              platform: p.platform,
              handle: p.handle.trim().replace(/^@/, ''),
              url: p.url || undefined,
            })
          } catch (e: any) {
            const detail = e?.response?.data?.detail
            const errMsg =
              typeof detail === 'string'
                ? detail
                : Array.isArray(detail)
                  ? detail.map((d: any) => d.msg).join(', ')
                  : 'Unknown error'
            ElMessage.warning({ message: `Platform @${p.handle}: ${errMsg}`, duration: 5000 })
          }
        }
      }
      ElMessage.success(t('form.created'))
      router.push('/kols')
    }
  } catch (err: any) {
    console.error('Submit error:', err)
    let msg = t('form.operation_failed')
    const detail = err?.response?.data?.detail
    if (typeof detail === 'string') {
      msg = detail
    } else if (Array.isArray(detail)) {
      // Pydantic validation errors
      msg = detail.map((e: any) => `${e.loc?.join('.')} — ${e.msg}`).join('; ')
    } else if (err?.message) {
      msg += `: ${err.message}`
    }
    ElMessage.error({ message: msg, duration: 5000, showClose: true })
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <div class="font-body">
    <div class="flex items-center justify-between mb-6">
      <button
        class="flex items-center gap-1 text-sm text-on-surface-variant hover:text-primary transition cursor-pointer"
        @click="router.back()"
      >
        <span class="material-symbols-outlined text-lg">arrow_back</span>
        {{ t('form.back') }}
      </button>
      <h1 class="font-headline text-xl font-bold text-on-surface">
        {{ isEdit ? t('form.edit_kol') : t('form.new_kol') }}
      </h1>
      <div></div>
    </div>

    <div ref="formRef" class="max-w-3xl mx-auto space-y-5">
      <!-- Basic Info -->
      <div class="bg-surface-card rounded-xl p-4 md:p-6 shadow-[0_20px_40px_rgba(77,65,223,0.04)]">
        <h3 class="font-headline font-bold text-on-surface mb-4">{{ t('form.basic_info') }}</h3>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label class="text-xs text-outline uppercase tracking-wider font-medium mb-1.5 block">{{
              t('form.kol_name')
            }}</label>
            <input
              v-model="form.name"
              :placeholder="t('form.kol_name_placeholder')"
              class="w-full px-3 py-2.5 rounded-lg bg-surface-low text-sm text-on-surface border-none focus:outline-none focus:ring-2 focus:ring-primary/20 min-h-[44px]"
            />
          </div>
          <div>
            <label class="text-xs text-outline uppercase tracking-wider font-medium mb-1.5 block"
              >{{ t('form.bd_pic') }} <span class="text-error">*</span></label
            >
            <select
              v-model="form.contact_person"
              class="w-full px-3 py-2.5 rounded-lg bg-surface-low text-sm text-on-surface border-none focus:outline-none focus:ring-2 focus:ring-primary/20 min-h-[44px] cursor-pointer"
            >
              <option value="" disabled>{{ t('form.select_bd') }}</option>
              <option v-for="bd in bdOptions" :key="bd.value" :value="bd.value">
                {{ bd.label }}
              </option>
            </select>
          </div>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4 mt-3">
          <div>
            <label class="text-xs text-outline uppercase tracking-wider font-medium mb-1.5 block"
              >{{ t('form.select_region') }} <span class="text-error">*</span></label
            >
            <select
              v-model="form.region_id"
              class="w-full px-3 py-2.5 rounded-lg bg-surface-low text-sm text-on-surface border-none focus:outline-none focus:ring-2 focus:ring-primary/20 min-h-[44px]"
            >
              <option value="" disabled>{{ t('form.select_region') }}</option>
              <option v-for="r in regionOptions" :key="r.value" :value="r.value">{{ r.label }}</option>
            </select>
          </div>
          <div>
            <label class="text-xs text-outline uppercase tracking-wider font-medium mb-1.5 block">{{
              t('form.referral_code')
            }}</label>
            <input
              v-model="form.referral_code"
              :placeholder="t('form.referral_code_placeholder')"
              class="w-full px-3 py-2.5 rounded-lg bg-surface-low text-sm text-on-surface border-none focus:outline-none focus:ring-2 focus:ring-primary/20 min-h-[44px]"
            />
          </div>
        </div>

        <!-- Contact Info -->
        <div v-if="contactMasked && isEdit" class="mt-3 px-4 py-3 bg-amber-50 rounded-lg flex items-center gap-2">
          <span class="material-symbols-outlined text-amber-600 text-lg">lock</span>
          <span class="text-sm text-amber-800">{{ t('form.contact_admin_only') }}</span>
        </div>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4 mt-3">
          <div>
            <label class="text-xs text-outline uppercase tracking-wider font-medium mb-1.5 block">
              {{ t('form.contact_telegram') }}
              <span v-if="contactMasked && isEdit" class="material-symbols-outlined text-xs text-amber-500 align-middle">lock</span>
            </label>
            <input
              v-if="!contactMasked || !isEdit"
              v-model="form.contact_info_telegram"
              :placeholder="t('form.contact_telegram_placeholder')"
              class="w-full px-3 py-2.5 rounded-lg bg-surface-low text-sm text-on-surface border-none focus:outline-none focus:ring-2 focus:ring-primary/20 min-h-[44px]"
            />
            <div v-else class="w-full px-3 py-2.5 rounded-lg bg-stone-100 text-sm text-stone-400 min-h-[44px] flex items-center">
              ******
            </div>
          </div>
          <div>
            <label class="text-xs text-outline uppercase tracking-wider font-medium mb-1.5 block">
              {{ t('form.contact_email') }}
              <span v-if="contactMasked && isEdit" class="material-symbols-outlined text-xs text-amber-500 align-middle">lock</span>
            </label>
            <input
              v-if="!contactMasked || !isEdit"
              v-model="form.contact_info_email"
              :placeholder="t('form.contact_email_placeholder')"
              class="w-full px-3 py-2.5 rounded-lg bg-surface-low text-sm text-on-surface border-none focus:outline-none focus:ring-2 focus:ring-primary/20 min-h-[44px]"
            />
            <div v-else class="w-full px-3 py-2.5 rounded-lg bg-stone-100 text-sm text-stone-400 min-h-[44px] flex items-center">
              ******
            </div>
          </div>
        </div>

        <!-- Tags — use plain buttons, no el-select re-render -->
        <div class="mt-4">
          <label class="text-xs text-outline uppercase tracking-wider font-medium mb-2 block">
            {{ t('form.tags') }} <span class="text-error">*</span>
          </label>
          <div class="mb-2">
            <span class="text-[10px] text-primary uppercase tracking-wider font-bold mr-2">{{
              t('form.product')
            }}</span>
            <span
              v-for="tag in productTags"
              :key="'p-' + tag"
              :class="[
                'inline-block px-2.5 py-1 rounded-full text-xs font-medium cursor-pointer mr-1.5 mb-1 select-none',
                form.tags.includes(tag)
                  ? 'bg-primary text-white'
                  : 'bg-primary-fixed/40 text-primary hover:bg-primary-fixed',
              ]"
              @click.prevent.stop="toggleTag(tag)"
              >{{ tag }}</span
            >
          </div>
          <div>
            <span class="text-[10px] text-outline uppercase tracking-wider font-bold mr-2">{{ t('form.crypto') }}</span>
            <span
              v-for="tag in cryptoTags"
              :key="'c-' + tag"
              :class="[
                'inline-block px-2.5 py-1 rounded-full text-xs font-medium cursor-pointer mr-1.5 mb-1 select-none',
                form.tags.includes(tag)
                  ? 'bg-primary text-white'
                  : 'bg-surface-low text-on-surface-variant hover:bg-surface-high',
              ]"
              @click.prevent.stop="toggleTag(tag)"
              >{{ tag }}</span
            >
          </div>
          <!-- Show selected tags -->
          <div v-if="form.tags.length" class="mt-2 text-xs text-outline">
            {{ t('form.selected') }}{{ form.tags.join(', ') }}
          </div>
        </div>

        <div class="mb-3">
          <textarea
            v-model="form.notes"
            rows="3"
            :placeholder="t('form.notes_placeholder')"
            class="w-full px-3 py-2.5 rounded-lg bg-surface-low text-sm text-on-surface border-none focus:outline-none focus:ring-2 focus:ring-primary/20"
          ></textarea>
        </div>
      </div>

      <!-- Platforms -->
      <div class="bg-surface-card rounded-xl p-4 md:p-6 shadow-[0_20px_40px_rgba(77,65,223,0.04)]">
        <div class="flex items-center justify-between mb-4">
          <h3 class="font-headline font-bold text-on-surface">
            {{ t('form.social_platforms') }} <span v-if="!isEdit" class="text-error">*</span>
          </h3>
          <button
            type="button"
            class="flex items-center gap-1 text-xs text-primary font-medium cursor-pointer min-h-[44px]"
            @click.prevent="addPlatformEntry"
          >
            <span class="material-symbols-outlined text-sm">add</span> {{ t('form.add') }}
          </button>
        </div>

        <!-- Existing platforms (edit mode) -->
        <div v-if="isEdit && existingPlatforms.length" class="mb-4">
          <div class="text-xs text-outline uppercase tracking-wider font-medium mb-2">{{ t('form.existing_platforms') }}</div>
          <div
            v-for="ep in existingPlatforms"
            :key="ep.id"
            class="flex items-center gap-2 mb-2 px-3 py-2 rounded-lg bg-surface-low"
          >
            <span class="px-2 py-0.5 rounded-full bg-primary-fixed/60 text-primary text-xs font-medium">{{ ep.platform }}</span>
            <span class="text-sm text-on-surface font-medium">@{{ ep.handle }}</span>
            <span v-if="ep.url" class="text-xs text-outline truncate flex-1">{{ ep.url }}</span>
            <button
              type="button"
              class="p-1 cursor-pointer"
              @click.prevent="removeExistingPlatform(ep.id)"
            >
              <span class="material-symbols-outlined text-error text-lg">close</span>
            </button>
          </div>
        </div>

        <!-- New platforms -->
        <div v-if="platformEntries.length" class="mb-2">
          <div v-if="isEdit && existingPlatforms.length" class="text-xs text-outline uppercase tracking-wider font-medium mb-2">{{ t('form.new_platforms') }}</div>
        </div>
        <div
          v-for="(entry, i) in platformEntries"
          :key="i"
          class="flex flex-col md:flex-row items-stretch md:items-center gap-2 mb-3"
        >
          <select
            v-model="entry.platform"
            class="px-3 py-2.5 rounded-lg bg-surface-low text-sm md:w-32 border-none focus:outline-none focus:ring-2 focus:ring-primary/20 min-h-[44px]"
          >
            <option value="">{{ t('form.platform') }}</option>
            <option v-for="p in platformOptions" :key="p" :value="p.toLowerCase()">{{ p }}</option>
          </select>
          <input
            v-model="entry.handle"
            :placeholder="t('form.handle_placeholder')"
            class="px-3 py-2.5 rounded-lg bg-surface-low text-sm flex-1 border-none focus:outline-none focus:ring-2 focus:ring-primary/20 min-h-[44px]"
          />
          <input
            v-model="entry.url"
            :placeholder="t('form.profile_url')"
            class="px-3 py-2.5 rounded-lg bg-surface-low text-sm flex-1 md:flex-[2] border-none focus:outline-none focus:ring-2 focus:ring-primary/20 min-h-[44px]"
          />
          <button
            type="button"
            class="p-2 cursor-pointer self-end md:self-auto min-h-[44px]"
            @click.prevent="removePlatformEntry(i)"
          >
            <span class="material-symbols-outlined text-error text-lg">close</span>
          </button>
        </div>
        <p v-if="!platformEntries.length && !existingPlatforms.length" class="text-xs text-outline">{{ t('form.add_social_hint') }}</p>

        <!-- Dedup warning -->
        <div v-if="dupWarning" class="mt-3 p-3 bg-red-50 rounded-lg">
          <div class="flex items-center gap-2 text-red-700 text-sm font-medium mb-1">
            <span class="material-symbols-outlined text-lg">block</span>
            {{ dupWarning }}
          </div>
          <div class="flex flex-wrap gap-2 mt-1">
            <span v-for="m in dupMatches" :key="m" class="text-xs text-red-600 bg-red-100 px-2 py-0.5 rounded-full">{{
              m
            }}</span>
          </div>
        </div>
      </div>

      <!-- Submit -->
      <div class="flex items-center gap-3 pt-2">
        <button
          :disabled="submitting || dupBlocked"
          type="button"
          class="flex-1 md:flex-none px-6 py-3 md:py-2.5 rounded-xl bg-gradient-to-r from-primary to-primary-container text-white text-sm font-semibold shadow-lg shadow-primary/20 transition cursor-pointer disabled:opacity-50 min-h-[44px]"
          @click.prevent="handleSubmit"
        >
          {{ submitting ? t('form.saving') : isEdit ? t('form.save_changes') : t('form.create_kol') }}
        </button>
        <button
          type="button"
          class="flex-1 md:flex-none px-6 py-3 md:py-2.5 rounded-xl bg-surface-low text-sm text-on-surface-variant font-medium hover:bg-surface-high transition cursor-pointer min-h-[44px]"
          @click.prevent="router.back()"
        >
          {{ t('form.cancel') }}
        </button>
      </div>
    </div>
  </div>
</template>
