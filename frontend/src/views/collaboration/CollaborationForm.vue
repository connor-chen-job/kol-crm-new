<script setup lang="ts">
import { onMounted, ref, computed, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useCollaborationStore } from '@/stores/collaboration'
import StatusBadge from '@/components/StatusBadge.vue'
import { CollaborationStatus, RebateType } from '@/types/collaboration'
import type { WhitelistPayload } from '@/types/collaboration'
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

// Whitelist dialog
const whitelistDialogVisible = ref(false)
const whitelistForm = ref<WhitelistPayload>({
  referral_code: '',
  wallet_id: '',
  rebate_type: [],
  meme_rebate_rate: undefined,
  futures_rebate_rate: undefined,
  card_vip_type: '',
  whitelisted_date: '',
})
const whitelistSubmitting = ref(false)

const statusLabels: Record<string, string> = {
  [CollaborationStatus.YET_ASSIGNED_BD]: '未分配BD',
  [CollaborationStatus.ASSIGNED_BD]: '已分配BD',
  [CollaborationStatus.CONTACTED]: '已联系',
  [CollaborationStatus.RESPONDED]: '已回复',
  [CollaborationStatus.CONFIRMED]: '已确认',
  [CollaborationStatus.WHITELISTED]: '已加白',
  [CollaborationStatus.REJECTED]: '已拒绝',
}

const rebateOptions = [
  { label: 'Meme', value: RebateType.MEME },
  { label: 'Card', value: RebateType.CARD },
  { label: 'Futures', value: RebateType.FUTURE },
]

const cardVipOptions = ['Silver', 'Gold', 'Platinum', 'Diamond', 'Black']

const nextStatusMap: Record<string, CollaborationStatus | null> = {
  [CollaborationStatus.YET_ASSIGNED_BD]: CollaborationStatus.ASSIGNED_BD,
  [CollaborationStatus.ASSIGNED_BD]: CollaborationStatus.CONTACTED,
  [CollaborationStatus.CONTACTED]: CollaborationStatus.RESPONDED,
  [CollaborationStatus.RESPONDED]: CollaborationStatus.CONFIRMED,
  [CollaborationStatus.CONFIRMED]: CollaborationStatus.WHITELISTED,
  [CollaborationStatus.WHITELISTED]: null,
  [CollaborationStatus.REJECTED]: null,
}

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
      // If URL has ?action=whitelist, open the whitelist dialog
      if (route.query.action === 'whitelist' && collab?.status === CollaborationStatus.CONFIRMED) {
        whitelistDialogVisible.value = true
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
  // If transitioning to whitelisted, open the whitelist dialog
  if (status === CollaborationStatus.WHITELISTED) {
    whitelistDialogVisible.value = true
    return
  }
  try {
    await store.updateStatus(collabId.value, status)
    ElMessage.success('状态已更新')
  } catch {
    ElMessage.error('状态更新失败')
  }
}

async function handleAdvanceStatus() {
  const current = store.currentCollaboration?.status
  if (!current) return
  const next = nextStatusMap[current]
  if (!next) return
  await handleStatusChange(next)
}

async function handleWhitelistSubmit() {
  whitelistSubmitting.value = true
  try {
    await store.whitelist(collabId.value, {
      referral_code: whitelistForm.value.referral_code || undefined,
      wallet_id: whitelistForm.value.wallet_id || undefined,
      rebate_type: whitelistForm.value.rebate_type?.length ? whitelistForm.value.rebate_type : undefined,
      meme_rebate_rate: whitelistForm.value.meme_rebate_rate,
      futures_rebate_rate: whitelistForm.value.futures_rebate_rate,
      card_vip_type: whitelistForm.value.card_vip_type || undefined,
      whitelisted_date: whitelistForm.value.whitelisted_date || undefined,
    })
    ElMessage.success('加白成功')
    whitelistDialogVisible.value = false
  } catch (err: any) {
    ElMessage.error(err.response?.data?.detail || '加白失败')
  } finally {
    whitelistSubmitting.value = false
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

// Show rebate rate fields conditionally
const showMemeRate = computed(() => whitelistForm.value.rebate_type?.includes(RebateType.MEME))
const showFuturesRate = computed(() => whitelistForm.value.rebate_type?.includes(RebateType.FUTURE))
const showCardVip = computed(() => whitelistForm.value.rebate_type?.includes(RebateType.CARD))
</script>

<template>
  <div v-loading="loading" class="collaboration-form">
    <div class="page-actions">
      <el-button :icon="ArrowLeft" @click="router.push('/collaborations')">返回看板</el-button>
      <div class="status-actions">
        <StatusBadge v-if="store.currentCollaboration" :status="store.currentCollaboration.status" />
        <el-button
          v-if="store.currentCollaboration && nextStatusMap[store.currentCollaboration.status]"
          type="primary"
          size="small"
          @click="handleAdvanceStatus"
        >
          推进至 {{ statusLabels[nextStatusMap[store.currentCollaboration.status]!] }} &rarr;
        </el-button>
      </div>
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
          <el-input v-model="form.assigned_bd" placeholder="负责BD的用户ID（可选，不填则为未分配）" />
        </el-form-item>
      </el-card>

      <!-- Detail Info (for existing collaborations) -->
      <el-card v-if="!isNew" shadow="never" style="margin-bottom: 16px">
        <template #header><span style="font-weight: 600">合作详情</span></template>
        <el-form-item label="KOL">
          <span>{{ store.currentCollaboration?.kol_name || '-' }}</span>
        </el-form-item>
        <el-form-item label="活动">
          <span>{{ store.currentCollaboration?.campaign_name || '-' }}</span>
        </el-form-item>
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

      <!-- Whitelist Info (readonly, for whitelisted collaborations) -->
      <el-card
        v-if="!isNew && store.currentCollaboration?.status === CollaborationStatus.WHITELISTED"
        shadow="never"
        style="margin-bottom: 16px"
      >
        <template #header>
          <div style="display: flex; align-items: center; gap: 8px">
            <span style="font-weight: 600">加白信息</span>
            <el-tag type="success" size="small">已加白</el-tag>
          </div>
        </template>
        <el-descriptions :column="2" border size="small">
          <el-descriptions-item label="Referral Code">
            {{ store.currentCollaboration.referral_code || '-' }}
          </el-descriptions-item>
          <el-descriptions-item label="Wallet ID (PayFi)">
            {{ store.currentCollaboration.wallet_id || '-' }}
          </el-descriptions-item>
          <el-descriptions-item label="Rebate 类型">
            <el-tag
              v-for="rt in store.currentCollaboration.rebate_type"
              :key="rt"
              size="small"
              type="warning"
              style="margin-right: 4px"
            >
              {{ rt }}
            </el-tag>
            <span v-if="!store.currentCollaboration.rebate_type?.length">-</span>
          </el-descriptions-item>
          <el-descriptions-item label="Meme Rebate Rate">
            {{
              store.currentCollaboration.meme_rebate_rate != null
                ? `${store.currentCollaboration.meme_rebate_rate}%`
                : '-'
            }}
          </el-descriptions-item>
          <el-descriptions-item label="Futures Rebate Rate">
            {{
              store.currentCollaboration.futures_rebate_rate != null
                ? `${store.currentCollaboration.futures_rebate_rate}%`
                : '-'
            }}
          </el-descriptions-item>
          <el-descriptions-item label="Card VIP Type">
            {{ store.currentCollaboration.card_vip_type || '-' }}
          </el-descriptions-item>
          <el-descriptions-item label="加白日期">
            {{ store.currentCollaboration.whitelisted_date || '-' }}
          </el-descriptions-item>
        </el-descriptions>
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
            {{ statusLabels[s] || s }}
          </el-button>
        </el-space>
      </el-card>
    </el-form>

    <!-- Whitelist Dialog -->
    <el-dialog v-model="whitelistDialogVisible" title="加白流程 - 信息收集" width="600px" :close-on-click-modal="false">
      <el-form label-width="140px">
        <el-form-item label="KOL Name">
          <span style="font-weight: 600">{{ store.currentCollaboration?.kol_name }}</span>
        </el-form-item>

        <el-form-item label="Referral Code">
          <el-input v-model="whitelistForm.referral_code" placeholder="输入Referral Code" />
        </el-form-item>

        <el-form-item label="Wallet ID (PayFi)">
          <el-input v-model="whitelistForm.wallet_id" placeholder="PayFi Wallet ID" />
          <div style="font-size: 12px; color: #909399; margin-top: 4px">仅 PayFi 需要，不会上传至系统</div>
        </el-form-item>

        <el-form-item label="Rebate Type">
          <el-checkbox-group v-model="whitelistForm.rebate_type">
            <el-checkbox v-for="opt in rebateOptions" :key="opt.value" :value="opt.value">
              {{ opt.label }}
            </el-checkbox>
          </el-checkbox-group>
        </el-form-item>

        <el-form-item v-if="showMemeRate" label="Meme Rebate Rate">
          <el-input-number
            v-model="whitelistForm.meme_rebate_rate"
            :min="0"
            :max="100"
            :precision="2"
            :step="0.5"
            placeholder="0.00"
            style="width: 180px"
          />
          <span style="margin-left: 8px">%</span>
        </el-form-item>

        <el-form-item v-if="showFuturesRate" label="Futures Rebate Rate">
          <el-input-number
            v-model="whitelistForm.futures_rebate_rate"
            :min="0"
            :max="100"
            :precision="2"
            :step="0.5"
            placeholder="0.00"
            style="width: 180px"
          />
          <span style="margin-left: 8px">%</span>
        </el-form-item>

        <el-form-item v-if="showCardVip" label="Card VIP Type">
          <el-select v-model="whitelistForm.card_vip_type" placeholder="选择VIP类型" style="width: 180px">
            <el-option v-for="v in cardVipOptions" :key="v" :label="v" :value="v" />
          </el-select>
        </el-form-item>

        <el-form-item label="加白日期">
          <el-date-picker
            v-model="whitelistForm.whitelisted_date"
            type="date"
            placeholder="选择加白日期"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="whitelistDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="whitelistSubmitting" @click="handleWhitelistSubmit"> 确认加白 </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped lang="scss">
.collaboration-form {
  .page-actions {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 16px;

    .status-actions {
      display: flex;
      align-items: center;
      gap: 12px;
    }
  }

  .step-nav {
    display: flex;
    gap: 8px;
    justify-content: center;
    margin-top: 16px;
  }
}
</style>
