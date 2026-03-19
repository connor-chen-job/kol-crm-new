<script setup lang="ts">
import { onMounted, ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useCollaborationStore } from '@/stores/collaboration'
import StatusBadge from '@/components/StatusBadge.vue'
import { CollaborationStatus } from '@/types/collaboration'
import type { FormInstance } from 'element-plus'
import { ElMessage } from 'element-plus'
import { ArrowLeft, Plus } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const store = useCollaborationStore()
const formRef = ref<FormInstance>()
const loading = ref(false)
const submitting = ref(false)

const collabId = computed(() => Number(route.params.id))
const isNew = computed(() => route.path.includes('/new') || !route.params.id)

const activeStep = ref(0)
const steps = [
  { title: '基本信息', status: [CollaborationStatus.IDENTIFIED, CollaborationStatus.CONTACTED] },
  { title: '谈判', status: [CollaborationStatus.NEGOTIATING, CollaborationStatus.AGREED] },
  { title: '内容审核', status: [CollaborationStatus.CONTENT_REVIEW] },
  { title: '发布链接', status: [CollaborationStatus.PUBLISHED] },
  { title: '付款', status: [CollaborationStatus.PAID] },
]

const form = ref({
  kol_id: undefined as number | undefined,
  campaign_id: undefined as number | undefined,
  content_type: '',
  content_brief: '',
  agreed_price: undefined as number | undefined,
  currency: 'CNY',
  content_url: '',
  publish_date: '',
  payment_date: '',
  notes: '',
})

// New link form
const linkForm = ref({ url: '', platform: '' })

onMounted(async () => {
  if (!isNew.value && collabId.value) {
    loading.value = true
    try {
      const collab = await store.fetchCollaboration(collabId.value)
      if (collab) {
        form.value.kol_id = collab.kol_id
        form.value.campaign_id = collab.campaign_id
        form.value.content_type = collab.content_type
        form.value.content_brief = collab.content_brief
        form.value.agreed_price = collab.agreed_price ?? undefined
        form.value.currency = collab.currency
        form.value.content_url = collab.content_url || ''
        form.value.publish_date = collab.publish_date || ''
        form.value.payment_date = collab.payment_date || ''
        form.value.notes = collab.notes

        // Set active step based on status
        const statusIdx = steps.findIndex((s) => s.status.includes(collab.status))
        activeStep.value = statusIdx >= 0 ? statusIdx : 0
      }
    } finally {
      loading.value = false
    }
  }
})

const contentTypeOptions = [
  { label: '视频', value: 'video' },
  { label: '图文', value: 'post' },
  { label: '直播', value: 'live' },
  { label: '故事', value: 'story' },
  { label: '短视频', value: 'short_video' },
]

const platformOptions = ['YouTube', 'Instagram', 'TikTok', 'Twitter', 'Bilibili', 'Xiaohongshu']

async function handleSave() {
  submitting.value = true
  try {
    if (isNew.value) {
      const payload = {
        kol_id: form.value.kol_id!,
        campaign_id: form.value.campaign_id!,
        content_type: form.value.content_type,
        content_brief: form.value.content_brief,
        agreed_price: form.value.agreed_price,
        currency: form.value.currency,
        notes: form.value.notes,
      }
      const created = await store.createCollaboration(payload)
      ElMessage.success('创建成功')
      router.push(`/collaborations/${created.id}`)
    } else {
      await store.updateCollaboration(collabId.value, {
        content_type: form.value.content_type,
        content_brief: form.value.content_brief,
        agreed_price: form.value.agreed_price,
        currency: form.value.currency,
        content_url: form.value.content_url || undefined,
        publish_date: form.value.publish_date || undefined,
        payment_date: form.value.payment_date || undefined,
        notes: form.value.notes,
      })
      ElMessage.success('保存成功')
    }
  } catch (err: any) {
    ElMessage.error(err.response?.data?.detail || '操作失败')
  } finally {
    submitting.value = false
  }
}

async function handleStatusChange(status: CollaborationStatus) {
  try {
    await store.updateStatus(collabId.value, status)
    ElMessage.success('状态已更新')
  } catch {
    ElMessage.error('状态更新失败')
  }
}

async function handleAddLink() {
  if (!linkForm.value.url || !linkForm.value.platform) {
    ElMessage.warning('请填写链接和平台')
    return
  }
  try {
    await store.addLink(collabId.value, linkForm.value)
    linkForm.value = { url: '', platform: '' }
    ElMessage.success('链接已添加')
  } catch {
    ElMessage.error('添加链接失败')
  }
}
</script>

<template>
  <div class="collaboration-form" v-loading="loading">
    <div class="page-actions">
      <el-button :icon="ArrowLeft" @click="router.push('/collaborations')">返回看板</el-button>
      <StatusBadge v-if="store.currentCollaboration" :status="store.currentCollaboration.status" />
    </div>

    <!-- Steps -->
    <el-steps :active="activeStep" finish-status="success" style="margin-bottom: 24px">
      <el-step v-for="step in steps" :key="step.title" :title="step.title" />
    </el-steps>

    <el-form ref="formRef" :model="form" label-width="100px" style="max-width: 700px">
      <!-- Step 0: Basic Info -->
      <el-card v-show="activeStep === 0" shadow="never" style="margin-bottom: 16px">
        <template #header><span style="font-weight: 600">基本信息</span></template>
        <el-form-item label="KOL ID" prop="kol_id" v-if="isNew">
          <el-input-number v-model="form.kol_id" :min="1" placeholder="输入KOL ID" />
        </el-form-item>
        <el-form-item label="活动 ID" prop="campaign_id" v-if="isNew">
          <el-input-number v-model="form.campaign_id" :min="1" placeholder="输入活动ID" />
        </el-form-item>
        <el-form-item label="内容类型">
          <el-select v-model="form.content_type" placeholder="选择内容类型">
            <el-option v-for="t in contentTypeOptions" :key="t.value" :label="t.label" :value="t.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="内容摘要">
          <el-input v-model="form.content_brief" type="textarea" :rows="3" placeholder="内容要求描述" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.notes" type="textarea" :rows="2" />
        </el-form-item>
      </el-card>

      <!-- Step 1: Negotiation -->
      <el-card v-show="activeStep === 1" shadow="never" style="margin-bottom: 16px">
        <template #header><span style="font-weight: 600">谈判信息</span></template>
        <el-form-item label="协议价格">
          <el-input-number v-model="form.agreed_price" :min="0" :precision="2" placeholder="价格" style="width: 200px" />
        </el-form-item>
        <el-form-item label="货币">
          <el-select v-model="form.currency" style="width: 120px">
            <el-option label="CNY" value="CNY" />
            <el-option label="USD" value="USD" />
            <el-option label="EUR" value="EUR" />
          </el-select>
        </el-form-item>
      </el-card>

      <!-- Step 2: Content Review -->
      <el-card v-show="activeStep === 2" shadow="never" style="margin-bottom: 16px">
        <template #header><span style="font-weight: 600">内容审核</span></template>
        <el-form-item label="内容链接">
          <el-input v-model="form.content_url" placeholder="提交的内容链接" />
        </el-form-item>
      </el-card>

      <!-- Step 3: Publish Link -->
      <el-card v-show="activeStep === 3" shadow="never" style="margin-bottom: 16px">
        <template #header><span style="font-weight: 600">发布信息</span></template>
        <el-form-item label="发布日期">
          <el-date-picker v-model="form.publish_date" type="date" placeholder="选择发布日期" value-format="YYYY-MM-DD" />
        </el-form-item>
        <el-divider>推广链接</el-divider>
        <div v-if="store.currentCollaboration?.links?.length" style="margin-bottom: 16px">
          <el-table :data="store.currentCollaboration.links" stripe size="small">
            <el-table-column prop="platform" label="平台" width="100" />
            <el-table-column prop="url" label="链接">
              <template #default="{ row }">
                <el-link :href="row.url" target="_blank" type="primary">{{ row.url }}</el-link>
              </template>
            </el-table-column>
            <el-table-column prop="clicks" label="点击" width="80" />
            <el-table-column prop="conversions" label="转化" width="80" />
          </el-table>
        </div>
        <div style="display: flex; gap: 8px; align-items: flex-start">
          <el-select v-model="linkForm.platform" placeholder="平台" style="width: 140px">
            <el-option v-for="p in platformOptions" :key="p" :label="p" :value="p.toLowerCase()" />
          </el-select>
          <el-input v-model="linkForm.url" placeholder="推广链接URL" style="flex: 1" />
          <el-button type="primary" :icon="Plus" @click="handleAddLink">添加</el-button>
        </div>
      </el-card>

      <!-- Step 4: Payment -->
      <el-card v-show="activeStep === 4" shadow="never" style="margin-bottom: 16px">
        <template #header><span style="font-weight: 600">付款信息</span></template>
        <el-form-item label="付款日期">
          <el-date-picker v-model="form.payment_date" type="date" placeholder="选择付款日期" value-format="YYYY-MM-DD" />
        </el-form-item>
      </el-card>

      <!-- Step Navigation -->
      <div class="step-nav">
        <el-button v-if="activeStep > 0" @click="activeStep--">上一步</el-button>
        <el-button v-if="activeStep < steps.length - 1" type="primary" @click="activeStep++">下一步</el-button>
        <el-button type="success" :loading="submitting" @click="handleSave">保存</el-button>
      </div>

      <!-- Status Change (for existing collaborations) -->
      <el-card v-if="!isNew && store.currentCollaboration" shadow="never" style="margin-top: 16px">
        <template #header><span style="font-weight: 600">状态变更</span></template>
        <el-space wrap>
          <el-button
            v-for="s in Object.values(CollaborationStatus)"
            :key="s"
            size="small"
            :type="store.currentCollaboration.status === s ? 'primary' : 'default'"
            :disabled="store.currentCollaboration.status === s"
            @click="handleStatusChange(s)"
          >
            {{ s }}
          </el-button>
        </el-space>
      </el-card>
    </el-form>
  </div>
</template>

<style scoped lang="scss">
.collaboration-form {
  .page-actions {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 16px;
  }

  .step-nav {
    display: flex;
    gap: 8px;
    justify-content: center;
    margin-top: 16px;
  }
}
</style>
