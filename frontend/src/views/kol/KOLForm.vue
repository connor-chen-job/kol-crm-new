<script setup lang="ts">
import { reactive, ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useKOLStore } from '@/stores/kol'
import { useI18n } from '@/i18n'
import type { FormInstance, FormRules } from 'element-plus'
import { ElMessage } from 'element-plus'

const { t, locale } = useI18n()
const route = useRoute()
const router = useRouter()
const kolStore = useKOLStore()
const formRef = ref<FormInstance>()
const loading = ref(false)
const submitting = ref(false)

const isEdit = computed(() => !!route.params.id)
const kolId = computed(() => route.params.id as string)

const form = reactive({
  name: '',
  contact_person: '',
  region_id: '',
  tags: [] as string[],
  contact_info: {} as Record<string, string>,
  pricing: {} as Record<string, string | number>,
  notes: '',
  referral_code: '',
})

const contactEntries = ref<{ key: string; value: string }[]>([])
const pricingEntries = ref<{ key: string; value: string }[]>([])
const platformEntries = ref<{ platform: string; handle: string; url: string }[]>([])

// Dedup: fuzzy match warning
const dupWarning = ref('')
const dupMatches = ref<string[]>([])

watch(() => form.name, (newName) => {
  if (!newName || newName.length < 2 || isEdit.value) {
    dupWarning.value = ''
    dupMatches.value = []
    return
  }
  // Check against existing KOLs
  const lower = newName.toLowerCase().trim()
  const matches = kolStore.kols.filter(k => {
    const kName = k.name.toLowerCase()
    // Exact match
    if (kName === lower) return true
    // Contains
    if (kName.includes(lower) || lower.includes(kName)) return true
    // Handle match
    const handles = (k.platforms || []).map(p => p.handle?.toLowerCase())
    if (handles.some(h => h && (h.includes(lower) || lower.includes(h)))) return true
    // Levenshtein-like: first 3 chars match + similar length
    if (lower.length >= 3 && kName.startsWith(lower.slice(0, 3)) && Math.abs(kName.length - lower.length) <= 3) return true
    return false
  })
  if (matches.length > 0) {
    dupMatches.value = matches.slice(0, 5).map(k => `${k.name} (@${k.platforms?.[0]?.handle || '?'})`)
    dupWarning.value = locale.value === 'zh'
      ? `发现 ${matches.length} 个相似 KOL，请确认是否重复`
      : `Found ${matches.length} similar KOL(s), please verify`
  } else {
    dupWarning.value = ''
    dupMatches.value = []
  }
})

const rules: FormRules = {
  name: [{ required: true, message: 'KOL name is required', trigger: 'blur' }],
}

const regionOptions = [
  { label: 'US', value: 'US' }, { label: 'China', value: 'CN' },
  { label: 'APAC', value: 'APAC' }, { label: 'Japan', value: 'JP' },
  { label: 'Korea', value: 'KR' }, { label: 'Europe', value: 'EU' },
  { label: 'LATAM', value: 'LATAM' }, { label: 'MEA', value: 'MEA' },
]

// Product tags (new!) + existing crypto tags
const productTags = ['Swap', 'Meme', 'RWA', 'Card', 'Future', 'Earn', 'US Stocks', 'QR Payment', 'Predictive Market']
const cryptoTags = ['DeFi', 'NFT', 'Trading', 'AI', 'Gaming', 'Infrastructure', 'Analysis', 'VC']
const allSuggestedTags = [...productTags, ...cryptoTags]

const platformOptions = ['Twitter', 'YouTube', 'Telegram', 'Discord', 'Instagram', 'TikTok']

onMounted(async () => {
  // Fetch KOLs list for dedup check
  if (kolStore.kols.length === 0) await kolStore.fetchKOLs()

  if (isEdit.value) {
    loading.value = true
    try {
      const kol = await kolStore.fetchKOL(kolId.value)
      if (kol) {
        form.name = kol.name
        form.contact_person = kol.contact_person
        form.region_id = kol.region_id || ''
        form.tags = [...kol.tags]
        form.notes = kol.notes
        contactEntries.value = Object.entries(kol.contact_info || {}).map(([key, value]) => ({ key, value }))
        pricingEntries.value = Object.entries(kol.pricing || {}).map(([key, value]) => ({ key, value: String(value) }))
      }
    } finally {
      loading.value = false
    }
  }
})

function addContactEntry() { contactEntries.value.push({ key: '', value: '' }) }
function removeContactEntry(i: number) { contactEntries.value.splice(i, 1) }
function addPricingEntry() { pricingEntries.value.push({ key: '', value: '' }) }
function removePricingEntry(i: number) { pricingEntries.value.splice(i, 1) }
function addPlatformEntry() { platformEntries.value.push({ platform: '', handle: '', url: '' }) }
function removePlatformEntry(i: number) { platformEntries.value.splice(i, 1) }

function toggleTag(tag: string) {
  const idx = form.tags.indexOf(tag)
  if (idx >= 0) form.tags.splice(idx, 1)
  else form.tags.push(tag)
}

async function handleSubmit() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return

  const contact_info: Record<string, string> = {}
  contactEntries.value.forEach(e => { if (e.key.trim()) contact_info[e.key.trim()] = e.value })
  const pricing: Record<string, string | number> = {}
  pricingEntries.value.forEach(e => {
    if (e.key.trim()) { const n = Number(e.value); pricing[e.key.trim()] = isNaN(n) ? e.value : n }
  })

  const payload = {
    name: form.name,
    contact_person: form.contact_person,
    region_id: form.region_id || undefined,
    tags: form.tags,
    contact_info,
    pricing,
    notes: form.notes,
  }

  submitting.value = true
  try {
    if (isEdit.value) {
      await kolStore.updateKOL(kolId.value, payload)
      ElMessage.success('Updated')
      router.push(`/kols/${kolId.value}`)
    } else {
      const newKol = await kolStore.createKOL(payload)
      for (const p of platformEntries.value) {
        if (p.platform && p.handle) await kolStore.addPlatform(newKol.id, p)
      }
      ElMessage.success('Created')
      router.push(`/kols/${newKol.id}`)
    }
  } catch (err: any) {
    ElMessage.error(err.response?.data?.detail || 'Operation failed')
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <div class="font-body" v-loading="loading">
    <!-- Header -->
    <div class="flex items-center justify-between mb-6">
      <button @click="router.back()" class="flex items-center gap-1 text-sm text-on-surface-variant hover:text-primary transition cursor-pointer">
        <span class="material-symbols-outlined text-lg">arrow_back</span>
        {{ locale === 'zh' ? '返回' : 'Back' }}
      </button>
      <h1 class="font-headline text-xl font-bold text-on-surface">
        {{ isEdit ? (locale === 'zh' ? '编辑 KOL' : 'Edit KOL') : (locale === 'zh' ? '新建 KOL' : 'New KOL') }}
      </h1>
      <div></div>
    </div>

    <el-form ref="formRef" :model="form" :rules="rules" label-position="top" class="max-w-3xl mx-auto space-y-5">

      <!-- Basic Info -->
      <div class="bg-surface-card rounded-xl p-6 shadow-[0_20px_40px_rgba(77,65,223,0.04)]">
        <h3 class="font-headline font-bold text-on-surface mb-4">{{ locale === 'zh' ? '基本信息' : 'Basic Info' }}</h3>
        <div class="grid grid-cols-2 gap-4">
          <el-form-item :label="locale === 'zh' ? 'KOL 名称' : 'KOL Name'" prop="name" class="col-span-2 md:col-span-1">
            <el-input v-model="form.name" placeholder="e.g. CryptoAlpha" />
          </el-form-item>
          <el-form-item :label="locale === 'zh' ? '联系人' : 'Contact Person'" class="col-span-2 md:col-span-1">
            <el-input v-model="form.contact_person" placeholder="e.g. Alex Chen" />
          </el-form-item>
        </div>

        <!-- Dedup warning -->
        <div v-if="dupWarning" class="mt-2 p-3 bg-amber-50 rounded-lg">
          <div class="flex items-center gap-2 text-amber-700 text-sm font-medium mb-1">
            <span class="material-symbols-outlined text-lg">warning</span>
            {{ dupWarning }}
          </div>
          <div class="flex flex-wrap gap-2 mt-1">
            <span v-for="m in dupMatches" :key="m" class="text-xs text-amber-600 bg-amber-100 px-2 py-0.5 rounded-full">{{ m }}</span>
          </div>
        </div>

        <div class="grid grid-cols-2 gap-4 mt-4">
          <el-form-item :label="locale === 'zh' ? '区域' : 'Region'">
            <el-select v-model="form.region_id" :placeholder="locale === 'zh' ? '选择区域' : 'Select region'" clearable class="w-full">
              <el-option v-for="r in regionOptions" :key="r.value" :label="r.label" :value="r.value" />
            </el-select>
          </el-form-item>
          <el-form-item label="Referral Code">
            <el-input v-model="form.referral_code" placeholder="e.g. REF-GAMEWIN-001" />
          </el-form-item>
        </div>

        <!-- Tags with product tags highlighted -->
        <div class="mt-2">
          <label class="text-xs text-outline uppercase tracking-wider font-medium mb-2 block">
            {{ locale === 'zh' ? '标签' : 'Tags' }}
          </label>
          <div class="mb-2">
            <span class="text-[10px] text-primary uppercase tracking-wider font-bold mr-2">Product</span>
            <button
              v-for="tag in productTags" :key="'p-'+tag"
              @click="toggleTag(tag)"
              :class="[
                'px-2.5 py-1 rounded-full text-xs font-medium transition cursor-pointer mr-1.5 mb-1',
                form.tags.includes(tag)
                  ? 'bg-primary text-white'
                  : 'bg-primary-fixed/40 text-primary hover:bg-primary-fixed'
              ]"
            >{{ tag }}</button>
          </div>
          <div>
            <span class="text-[10px] text-outline uppercase tracking-wider font-bold mr-2">Crypto</span>
            <button
              v-for="tag in cryptoTags" :key="'c-'+tag"
              @click="toggleTag(tag)"
              :class="[
                'px-2.5 py-1 rounded-full text-xs font-medium transition cursor-pointer mr-1.5 mb-1',
                form.tags.includes(tag)
                  ? 'bg-primary text-white'
                  : 'bg-surface-low text-on-surface-variant hover:bg-surface-high'
              ]"
            >{{ tag }}</button>
          </div>
          <!-- Custom tag input -->
          <el-select v-model="form.tags" multiple filterable allow-create default-first-option
            :placeholder="locale === 'zh' ? '输入自定义标签后回车' : 'Type custom tag and press Enter'"
            class="w-full mt-2" />
        </div>

        <el-form-item :label="locale === 'zh' ? '备注' : 'Notes'" class="mt-4">
          <el-input v-model="form.notes" type="textarea" :rows="3" placeholder="Internal notes..." />
        </el-form-item>
      </div>

      <!-- Contact Info -->
      <div class="bg-surface-card rounded-xl p-6 shadow-[0_20px_40px_rgba(77,65,223,0.04)]">
        <div class="flex items-center justify-between mb-4">
          <h3 class="font-headline font-bold text-on-surface">{{ locale === 'zh' ? '联系信息' : 'Contact Info' }}</h3>
          <button @click="addContactEntry" class="flex items-center gap-1 text-xs text-primary font-medium cursor-pointer">
            <span class="material-symbols-outlined text-sm">add</span> Add
          </button>
        </div>
        <div v-for="(entry, i) in contactEntries" :key="i" class="flex items-center gap-2 mb-2">
          <input v-model="entry.key" placeholder="Type (email, telegram...)" class="px-3 py-2 rounded-lg bg-surface-low text-sm flex-1 border-none focus:outline-none focus:ring-2 focus:ring-primary/20" />
          <input v-model="entry.value" placeholder="Value" class="px-3 py-2 rounded-lg bg-surface-low text-sm flex-[2] border-none focus:outline-none focus:ring-2 focus:ring-primary/20" />
          <button @click="removeContactEntry(i)" class="p-1 cursor-pointer"><span class="material-symbols-outlined text-error text-lg">close</span></button>
        </div>
        <p v-if="!contactEntries.length" class="text-xs text-outline">Click Add to enter contact details</p>
      </div>

      <!-- Pricing -->
      <div class="bg-surface-card rounded-xl p-6 shadow-[0_20px_40px_rgba(77,65,223,0.04)]">
        <div class="flex items-center justify-between mb-4">
          <h3 class="font-headline font-bold text-on-surface">{{ locale === 'zh' ? '报价信息' : 'Pricing' }}</h3>
          <button @click="addPricingEntry" class="flex items-center gap-1 text-xs text-primary font-medium cursor-pointer">
            <span class="material-symbols-outlined text-sm">add</span> Add
          </button>
        </div>
        <div v-for="(entry, i) in pricingEntries" :key="i" class="flex items-center gap-2 mb-2">
          <input v-model="entry.key" placeholder="Item (tweet, video...)" class="px-3 py-2 rounded-lg bg-surface-low text-sm flex-1 border-none focus:outline-none focus:ring-2 focus:ring-primary/20" />
          <input v-model="entry.value" placeholder="Price ($)" class="px-3 py-2 rounded-lg bg-surface-low text-sm flex-1 border-none focus:outline-none focus:ring-2 focus:ring-primary/20" />
          <button @click="removePricingEntry(i)" class="p-1 cursor-pointer"><span class="material-symbols-outlined text-error text-lg">close</span></button>
        </div>
        <p v-if="!pricingEntries.length" class="text-xs text-outline">Click Add to enter pricing</p>
      </div>

      <!-- Platforms (new KOL only) -->
      <div v-if="!isEdit" class="bg-surface-card rounded-xl p-6 shadow-[0_20px_40px_rgba(77,65,223,0.04)]">
        <div class="flex items-center justify-between mb-4">
          <h3 class="font-headline font-bold text-on-surface">{{ locale === 'zh' ? '平台账号' : 'Social Platforms' }}</h3>
          <button @click="addPlatformEntry" class="flex items-center gap-1 text-xs text-primary font-medium cursor-pointer">
            <span class="material-symbols-outlined text-sm">add</span> Add
          </button>
        </div>
        <div v-for="(entry, i) in platformEntries" :key="i" class="flex items-center gap-2 mb-2">
          <select v-model="entry.platform" class="px-3 py-2 rounded-lg bg-surface-low text-sm w-32 border-none focus:outline-none focus:ring-2 focus:ring-primary/20">
            <option value="">Platform</option>
            <option v-for="p in platformOptions" :key="p" :value="p.toLowerCase()">{{ p }}</option>
          </select>
          <input v-model="entry.handle" placeholder="Handle" class="px-3 py-2 rounded-lg bg-surface-low text-sm flex-1 border-none focus:outline-none focus:ring-2 focus:ring-primary/20" />
          <input v-model="entry.url" placeholder="Profile URL" class="px-3 py-2 rounded-lg bg-surface-low text-sm flex-[2] border-none focus:outline-none focus:ring-2 focus:ring-primary/20" />
          <button @click="removePlatformEntry(i)" class="p-1 cursor-pointer"><span class="material-symbols-outlined text-error text-lg">close</span></button>
        </div>
        <p v-if="!platformEntries.length" class="text-xs text-outline">Click Add to link social accounts</p>
      </div>

      <!-- Submit -->
      <div class="flex items-center gap-3 pt-2">
        <button @click="handleSubmit" :disabled="submitting"
          class="px-6 py-2.5 rounded-xl bg-gradient-to-r from-primary to-primary-container text-white text-sm font-semibold shadow-lg shadow-primary/20 transition cursor-pointer disabled:opacity-50">
          {{ submitting ? 'Saving...' : (isEdit ? 'Save Changes' : 'Create KOL') }}
        </button>
        <button @click="router.back()" class="px-6 py-2.5 rounded-xl bg-surface-low text-sm text-on-surface-variant font-medium hover:bg-surface-high transition cursor-pointer">
          Cancel
        </button>
      </div>
    </el-form>
  </div>
</template>
