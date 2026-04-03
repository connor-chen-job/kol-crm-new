<script setup lang="ts">
import { onMounted, watch, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useCampaignStore } from '@/stores/campaign'
import StatusBadge from '@/components/StatusBadge.vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'

import { useI18n } from '@/i18n'

const { t } = useI18n()
const router = useRouter()
const store = useCampaignStore()

onMounted(() => {
  store.fetchCampaigns()
})

watch(
  () => [store.page, store.pageSize, store.statusFilter],
  () => store.fetchCampaigns(),
)

const statusOptions = computed(() => [
  { label: t('campaign.status_all'), value: '' },
  { label: t('campaign.status_draft'), value: 'draft' },
  { label: t('campaign.status_active'), value: 'active' },
  { label: t('campaign.status_paused'), value: 'paused' },
  { label: t('campaign.status_completed'), value: 'completed' },
  { label: t('campaign.status_cancelled'), value: 'cancelled' },
])

function handleView(id: string) {
  router.push(`/campaigns/${id}`)
}

function handleReport(id: string) {
  router.push(`/campaigns/${id}/report`)
}

async function handleDelete(id: string) {
  await ElMessageBox.confirm(t('campaign.delete_confirm'), t('kols.confirm'), { type: 'warning' })
  try {
    await store.deleteCampaign(id)
    ElMessage.success(t('campaign.deleted'))
  } catch {
    ElMessage.error(t('campaign.delete_failed'))
  }
}

function formatCurrency(val: number): string {
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(val)
}

// Placeholder for create dialog
const showCreateDialog = () => {
  router.push('/campaigns/new') // Can be routed or use a dialog
}
</script>

<template>
  <div class="campaign-list">
    <el-card shadow="never">
      <template #header>
        <div class="card-header">
          <div class="header-left">
            <span style="font-weight: 600">{{ t('campaign.list_title') }}</span>
            <el-select
              v-model="store.statusFilter"
              :placeholder="t('campaign.filter_status')"
              clearable
              style="margin-left: 16px; width: 130px"
            >
              <el-option v-for="s in statusOptions" :key="s.value" :label="s.label" :value="s.value || undefined" />
            </el-select>
          </div>
          <el-button type="primary" :icon="Plus" @click="showCreateDialog">{{ t('campaign.new_campaign') }}</el-button>
        </div>
      </template>

      <el-table v-loading="store.loading" :data="store.campaigns" stripe style="width: 100%">
        <el-table-column prop="name" :label="t('campaign.col_name')" min-width="200">
          <template #default="{ row }">
            <el-link type="primary" @click="handleView(row.id)">{{ row.name }}</el-link>
          </template>
        </el-table-column>
        <el-table-column prop="status" :label="t('campaign.col_status')" width="100">
          <template #default="{ row }">
            <StatusBadge :status="row.status" />
          </template>
        </el-table-column>
        <el-table-column prop="start_date" :label="t('campaign.col_start')" width="120" />
        <el-table-column prop="end_date" :label="t('campaign.col_end')" width="120" />
        <el-table-column prop="budget" :label="t('campaign.col_budget')" width="130">
          <template #default="{ row }">{{ formatCurrency(row.budget) }}</template>
        </el-table-column>
        <el-table-column prop="collaboration_count" :label="t('campaign.col_collabs')" width="80" />
        <el-table-column :label="t('campaign.col_actions')" width="220" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="handleView(row.id)">{{ t('campaign.details') }}</el-button>
            <el-button size="small" type="success" @click="handleReport(row.id)">{{ t('campaign.report') }}</el-button>
            <el-button size="small" type="danger" @click="handleDelete(row.id)">{{ t('campaign.delete') }}</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="store.page"
          v-model:page-size="store.pageSize"
          :total="store.total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          background
        />
      </div>
    </el-card>
  </div>
</template>

<style scoped lang="scss">
.campaign-list {
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;

    .header-left {
      display: flex;
      align-items: center;
    }
  }

  .pagination-wrapper {
    display: flex;
    justify-content: flex-end;
    margin-top: 16px;
  }
}
</style>
