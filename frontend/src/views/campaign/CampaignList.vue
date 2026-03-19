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
  { label: '全部', value: '' },
  { label: '草稿', value: 'draft' },
  { label: '进行中', value: 'active' },
  { label: '已暂停', value: 'paused' },
  { label: '已完成', value: 'completed' },
  { label: '已取消', value: 'cancelled' },
]

function handleView(id: number) {
  router.push(`/campaigns/${id}`)
}

function handleReport(id: number) {
  router.push(`/campaigns/${id}/report`)
}

async function handleDelete(id: number) {
  await ElMessageBox.confirm('确认删除该活动？', '提示', { type: 'warning' })
  try {
    await store.deleteCampaign(id)
    ElMessage.success('删除成功')
  } catch {
    ElMessage.error('删除失败')
  }
}

function formatCurrency(val: number): string {
  return new Intl.NumberFormat('zh-CN', { style: 'currency', currency: 'CNY' }).format(val)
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
            <span style="font-weight: 600">活动列表</span>
            <el-select
              v-model="store.statusFilter"
              placeholder="筛选状态"
              clearable
              style="margin-left: 16px; width: 130px"
            >
              <el-option v-for="s in statusOptions" :key="s.value" :label="s.label" :value="s.value || undefined" />
            </el-select>
          </div>
          <el-button type="primary" :icon="Plus" @click="showCreateDialog">新建活动</el-button>
        </div>
      </template>

      <el-table v-loading="store.loading" :data="store.campaigns" stripe style="width: 100%">
        <el-table-column prop="name" label="活动名称" min-width="200">
          <template #default="{ row }">
            <el-link type="primary" @click="handleView(row.id)">{{ row.name }}</el-link>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <StatusBadge :status="row.status" />
          </template>
        </el-table-column>
        <el-table-column prop="start_date" label="开始日期" width="120" />
        <el-table-column prop="end_date" label="结束日期" width="120" />
        <el-table-column prop="budget" label="预算" width="130">
          <template #default="{ row }">{{ formatCurrency(row.budget) }}</template>
        </el-table-column>
        <el-table-column prop="spent" label="已花费" width="130">
          <template #default="{ row }">{{ formatCurrency(row.spent) }}</template>
        </el-table-column>
        <el-table-column prop="collaboration_count" label="合作数" width="80" />
        <el-table-column prop="target_regions" label="目标地区" min-width="150">
          <template #default="{ row }">
            <el-tag v-for="r in (row.target_regions || [])" :key="r" size="small" style="margin-right: 4px">{{ r }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="220" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="handleView(row.id)">详情</el-button>
            <el-button size="small" type="success" @click="handleReport(row.id)">报告</el-button>
            <el-button size="small" type="danger" @click="handleDelete(row.id)">删除</el-button>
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
