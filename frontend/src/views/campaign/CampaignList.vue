<script setup lang="ts">
import { onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useCampaignStore } from '@/stores/campaign'
import StatusBadge from '@/components/StatusBadge.vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'

const router = useRouter()
const store = useCampaignStore()

onMounted(() => {
  store.fetchCampaigns()
})

watch(
  () => [store.page, store.pageSize, store.statusFilter],
  () => store.fetchCampaigns(),
)

const statusOptions = [
  { label: 'All', value: '' },
  { label: 'Draft', value: 'draft' },
  { label: 'Active', value: 'active' },
  { label: 'Paused', value: 'paused' },
  { label: 'Completed', value: 'completed' },
  { label: 'Cancelled', value: 'cancelled' },
]

function handleView(id: string) {
  router.push(`/campaigns/${id}`)
}

function handleReport(id: string) {
  router.push(`/campaigns/${id}/report`)
}

async function handleDelete(id: string) {
  await ElMessageBox.confirm('Are you sure you want to delete this campaign?', 'Confirm', { type: 'warning' })
  try {
    await store.deleteCampaign(id)
    ElMessage.success('Deleted successfully')
  } catch {
    ElMessage.error('Delete failed')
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
            <span style="font-weight: 600">Campaign List</span>
            <el-select
              v-model="store.statusFilter"
              placeholder="Filter by status"
              clearable
              style="margin-left: 16px; width: 130px"
            >
              <el-option v-for="s in statusOptions" :key="s.value" :label="s.label" :value="s.value || undefined" />
            </el-select>
          </div>
          <el-button type="primary" :icon="Plus" @click="showCreateDialog">New Campaign</el-button>
        </div>
      </template>

      <el-table v-loading="store.loading" :data="store.campaigns" stripe style="width: 100%">
        <el-table-column prop="name" label="Campaign Name" min-width="200">
          <template #default="{ row }">
            <el-link type="primary" @click="handleView(row.id)">{{ row.name }}</el-link>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="Status" width="100">
          <template #default="{ row }">
            <StatusBadge :status="row.status" />
          </template>
        </el-table-column>
        <el-table-column prop="start_date" label="Start Date" width="120" />
        <el-table-column prop="end_date" label="End Date" width="120" />
        <el-table-column prop="budget" label="Budget" width="130">
          <template #default="{ row }">{{ formatCurrency(row.budget) }}</template>
        </el-table-column>
        <el-table-column prop="collaboration_count" label="Collabs" width="80" />
        <el-table-column label="Actions" width="220" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="handleView(row.id)">Details</el-button>
            <el-button size="small" type="success" @click="handleReport(row.id)">Report</el-button>
            <el-button size="small" type="danger" @click="handleDelete(row.id)">Delete</el-button>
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
