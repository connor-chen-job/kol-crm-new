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

const collabId = computed(() => route.params.id as string)
const isNew = computed(() => route.path.includes('/new') || !route.params.id)

const form = ref({
  kol_id: '' as string,
  campaign_id: '' as string,
  assigned_bd: '' as string,
  agreed_price: undefined as number | undefined,
  contract_notes: '',
  publish_deadline: '',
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
        form.value.assigned_bd = collab.assigned_bd || ''
        form.value.agreed_price = collab.agreed_price ?? undefined
        form.value.contract_notes = collab.contract_notes || ''
        form.value.publish_deadline = collab.publish_deadline || ''
      }
    } finally {
      loading.value = false
    }
  }
})

const platformOptions = ['YouTube', 'Instagram', 'TikTok', 'Twitter', 'Bilibili', 'Xiaohongshu']

async function handleSave() {
  submitting.value = true
  try {
    if (isNew.value) {
      const payload = {
        kol_id: form.value.kol_id,
        campaign_id: form.value.campaign_id,
        assigned_bd: form.value.assigned_bd || undefined,
      }
      const created = await store.createCollaboration(payload)
      ElMessage.success('创建成功')
      router.push(`/collaborations/${created.id}`)
    } else {
      await store.updateCollaboration(collabId.value, {
        agreed_price: form.value.agreed_price,
        contract_notes: form.value.contract_notes || undefined,
        publish_deadline: form.value.publish_deadline || undefined,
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

    <el-form ref="formRef" :model="form" label-width="100px" style="max-width: 700px">
      <!-- Basic Info (for new collaborations) -->
      <el-card v-if="isNew" shadow="never" style="margin-bottom: 16px">
        <template #header><span style="font-weight: 600">基本信息</span></template>
        <el-form-item label="KOL ID" prop="kol_id">
          <el-input v-model="form.kol_id" placeholder="输入KOL ID" />
        </el-form-item>
        <el-form-item label="活动 ID" prop="campaign_id">
          <el-input v-model="form.campaign_id" placeholder="输入活动ID" />
        </el-form-item>
        <el-form-item label="负责BD">
          <el-input v-model="form.assigned_bd" placeholder="负责BD的用户ID（可选）" />
        </el-form-item>
      </el-card>

      <!-- Detail Info (for existing collaborations) -->
      <el-card v-if="!isNew" shadow="never" style="margin-bottom: 16px">
        <template #header><span style="font-weight: 600">合作详情</span></template>
        <el-form-item label="协议价格">
          <el-input-number
            v-model="form.agreed_price"
            :min="0"
            :precision="2"
            placeholder="价格"
            style="width: 200px"
          />
        </el-form-item>
        <el-form-item label="合同备注">
          <el-input v-model="form.contract_notes" type="textarea" :rows="3" placeholder="合同备注信息" />
        </el-form-item>
        <el-form-item label="发布截止">
          <el-date-picker
            v-model="form.publish_deadline"
            type="date"
            placeholder="选择发布截止日期"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
      </el-card>

      <!-- Links (for existing collaborations) -->
      <el-card v-if="!isNew" shadow="never" style="margin-bottom: 16px">
        <template #header><span style="font-weight: 600">推广链接</span></template>
        <div v-if="store.currentCollaboration?.links?.length" style="margin-bottom: 16px">
          <el-table :data="store.currentCollaboration.links" stripe size="small">
            <el-table-column prop="platform" label="平台" width="100" />
            <el-table-column prop="url" label="链接">
              <template #default="{ row }">
                <el-link :href="row.url" target="_blank" type="primary">{{ row.url }}</el-link>
              </template>
            </el-table-column>
            <el-table-column prop="published_at" label="发布时间" width="160">
              <template #default="{ row }">{{ row.published_at || '-' }}</template>
            </el-table-column>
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

      <div class="step-nav">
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
