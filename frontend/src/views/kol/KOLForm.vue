<script setup lang="ts">
import { reactive, ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useKOLStore } from '@/stores/kol'
import type { FormInstance, FormRules } from 'element-plus'
import { ElMessage } from 'element-plus'
import { Plus, Delete } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const kolStore = useKOLStore()
const formRef = ref<FormInstance>()
const loading = ref(false)
const submitting = ref(false)

const isEdit = computed(() => !!route.params.id)
const kolId = computed(() => Number(route.params.id))

const form = reactive({
  name: '',
  region: '',
  language: '',
  tags: [] as string[],
  contact_info: {} as Record<string, string>,
  pricing: {} as Record<string, string | number>,
  notes: '',
  source: 'manual',
})

// Dynamic contact/pricing entries
const contactEntries = ref<{ key: string; value: string }[]>([])
const pricingEntries = ref<{ key: string; value: string }[]>([])

// Platform entries for new KOL
const platformEntries = ref<{ platform: string; platform_id: string; username: string; url: string }[]>([])

const rules: FormRules = {
  name: [{ required: true, message: '请输入KOL名称', trigger: 'blur' }],
  region: [{ required: true, message: '请选择地区', trigger: 'change' }],
  language: [{ required: true, message: '请输入语言', trigger: 'blur' }],
  source: [{ required: true, message: '请选择来源', trigger: 'change' }],
}

const regionOptions = [
  { label: '中国', value: 'CN' },
  { label: '美国', value: 'US' },
  { label: '日本', value: 'JP' },
  { label: '韩国', value: 'KR' },
  { label: '东南亚', value: 'SEA' },
  { label: '欧洲', value: 'EU' },
  { label: '其他', value: 'OTHER' },
]

const platformOptions = ['YouTube', 'Instagram', 'TikTok', 'Twitter', 'Bilibili', 'Xiaohongshu', 'Weibo', 'Douyin']

onMounted(async () => {
  if (isEdit.value) {
    loading.value = true
    try {
      const kol = await kolStore.fetchKOL(kolId.value)
      if (kol) {
        form.name = kol.name
        form.region = kol.region
        form.language = kol.language
        form.tags = [...kol.tags]
        form.notes = kol.notes
        form.source = kol.source
        contactEntries.value = Object.entries(kol.contact_info || {}).map(([key, value]) => ({ key, value }))
        pricingEntries.value = Object.entries(kol.pricing || {}).map(([key, value]) => ({ key, value: String(value) }))
      }
    } finally {
      loading.value = false
    }
  }
})

function addContactEntry() {
  contactEntries.value.push({ key: '', value: '' })
}

function removeContactEntry(index: number) {
  contactEntries.value.splice(index, 1)
}

function addPricingEntry() {
  pricingEntries.value.push({ key: '', value: '' })
}

function removePricingEntry(index: number) {
  pricingEntries.value.splice(index, 1)
}

function addPlatformEntry() {
  platformEntries.value.push({ platform: '', platform_id: '', username: '', url: '' })
}

function removePlatformEntry(index: number) {
  platformEntries.value.splice(index, 1)
}

async function handleSubmit() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return

  // Build contact_info and pricing from entries
  const contact_info: Record<string, string> = {}
  contactEntries.value.forEach((e) => {
    if (e.key.trim()) contact_info[e.key.trim()] = e.value
  })

  const pricing: Record<string, string | number> = {}
  pricingEntries.value.forEach((e) => {
    if (e.key.trim()) {
      const numVal = Number(e.value)
      pricing[e.key.trim()] = isNaN(numVal) ? e.value : numVal
    }
  })

  const payload = {
    name: form.name,
    region: form.region,
    language: form.language,
    tags: form.tags,
    contact_info,
    pricing,
    notes: form.notes,
    source: form.source,
  }

  submitting.value = true
  try {
    if (isEdit.value) {
      await kolStore.updateKOL(kolId.value, payload)
      ElMessage.success('更新成功')
      router.push(`/kols/${kolId.value}`)
    } else {
      const newKol = await kolStore.createKOL(payload)
      // Add platforms for new KOL
      for (const p of platformEntries.value) {
        if (p.platform && p.username) {
          await kolStore.addPlatform(newKol.id, p)
        }
      }
      ElMessage.success('创建成功')
      router.push(`/kols/${newKol.id}`)
    }
  } catch (err: any) {
    ElMessage.error(err.response?.data?.detail || '操作失败')
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <div class="kol-form" v-loading="loading">
    <el-page-header @back="router.back()" :content="isEdit ? '编辑KOL' : '新建KOL'" style="margin-bottom: 20px" />

    <el-form ref="formRef" :model="form" :rules="rules" label-width="100px" size="default" style="max-width: 800px">
      <!-- Basic Info -->
      <el-card shadow="never" style="margin-bottom: 16px">
        <template #header><span style="font-weight: 600">基本信息</span></template>
        <el-form-item label="名称" prop="name">
          <el-input v-model="form.name" placeholder="输入KOL名称" />
        </el-form-item>
        <el-form-item label="地区" prop="region">
          <el-select v-model="form.region" placeholder="选择地区">
            <el-option v-for="r in regionOptions" :key="r.value" :label="r.label" :value="r.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="语言" prop="language">
          <el-input v-model="form.language" placeholder="例如: zh-CN, en, ja" />
        </el-form-item>
        <el-form-item label="来源" prop="source">
          <el-select v-model="form.source" placeholder="选择来源">
            <el-option label="手动录入" value="manual" />
            <el-option label="爬虫抓取" value="crawler" />
            <el-option label="批量导入" value="import" />
            <el-option label="API同步" value="api" />
          </el-select>
        </el-form-item>
        <el-form-item label="标签">
          <el-select v-model="form.tags" multiple filterable allow-create default-first-option placeholder="输入标签后回车添加">
          </el-select>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.notes" type="textarea" :rows="3" placeholder="备注信息" />
        </el-form-item>
      </el-card>

      <!-- Contact Info -->
      <el-card shadow="never" style="margin-bottom: 16px">
        <template #header>
          <div style="display: flex; justify-content: space-between; align-items: center">
            <span style="font-weight: 600">联系信息</span>
            <el-button size="small" :icon="Plus" @click="addContactEntry">添加</el-button>
          </div>
        </template>
        <div v-for="(entry, index) in contactEntries" :key="index" class="dynamic-entry">
          <el-input v-model="entry.key" placeholder="类型 (如: email, wechat)" style="width: 200px" />
          <el-input v-model="entry.value" placeholder="联系方式" style="flex: 1; margin: 0 8px" />
          <el-button :icon="Delete" circle type="danger" size="small" @click="removeContactEntry(index)" />
        </div>
        <el-empty v-if="contactEntries.length === 0" :image-size="40" description="点击添加联系方式" />
      </el-card>

      <!-- Pricing -->
      <el-card shadow="never" style="margin-bottom: 16px">
        <template #header>
          <div style="display: flex; justify-content: space-between; align-items: center">
            <span style="font-weight: 600">报价信息</span>
            <el-button size="small" :icon="Plus" @click="addPricingEntry">添加</el-button>
          </div>
        </template>
        <div v-for="(entry, index) in pricingEntries" :key="index" class="dynamic-entry">
          <el-input v-model="entry.key" placeholder="项目 (如: 视频报价, 图文报价)" style="width: 200px" />
          <el-input v-model="entry.value" placeholder="价格" style="flex: 1; margin: 0 8px" />
          <el-button :icon="Delete" circle type="danger" size="small" @click="removePricingEntry(index)" />
        </div>
        <el-empty v-if="pricingEntries.length === 0" :image-size="40" description="点击添加报价项目" />
      </el-card>

      <!-- Platforms (only for new KOL) -->
      <el-card v-if="!isEdit" shadow="never" style="margin-bottom: 16px">
        <template #header>
          <div style="display: flex; justify-content: space-between; align-items: center">
            <span style="font-weight: 600">平台账号</span>
            <el-button size="small" :icon="Plus" @click="addPlatformEntry">添加</el-button>
          </div>
        </template>
        <div v-for="(entry, index) in platformEntries" :key="index" class="platform-entry">
          <el-select v-model="entry.platform" placeholder="平台" style="width: 140px">
            <el-option v-for="p in platformOptions" :key="p" :label="p" :value="p.toLowerCase()" />
          </el-select>
          <el-input v-model="entry.username" placeholder="用户名" style="width: 150px; margin-left: 8px" />
          <el-input v-model="entry.platform_id" placeholder="平台ID" style="width: 150px; margin-left: 8px" />
          <el-input v-model="entry.url" placeholder="主页链接" style="flex: 1; margin: 0 8px" />
          <el-button :icon="Delete" circle type="danger" size="small" @click="removePlatformEntry(index)" />
        </div>
        <el-empty v-if="platformEntries.length === 0" :image-size="40" description="点击添加平台账号" />
      </el-card>

      <el-form-item>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">
          {{ isEdit ? '保存修改' : '创建KOL' }}
        </el-button>
        <el-button @click="router.back()">取消</el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<style scoped lang="scss">
.kol-form {
  .dynamic-entry,
  .platform-entry {
    display: flex;
    align-items: center;
    margin-bottom: 10px;
  }
}
</style>
