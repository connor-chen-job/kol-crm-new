<script setup lang="ts">
import { ref, onMounted } from 'vue'
import MetricsCard from '@/components/MetricsCard.vue'
import { User, Promotion, Connection, Monitor } from '@element-plus/icons-vue'
import client from '@/api/client'

const stats = ref({
  total_kols: 0,
  active_campaigns: 0,
  pending_collaborations: 0,
  crawl_jobs: 0,
})

const recentActivities = ref<
  { id: string; type: string; description: string; time: string }[]
>([])

const loading = ref(false)

onMounted(async () => {
  loading.value = true
  try {
    const { data } = await client.get('/dashboard/stats')
    stats.value = data
  } catch {
    // Use placeholder data on error
    stats.value = { total_kols: 0, active_campaigns: 0, pending_collaborations: 0, crawl_jobs: 0 }
  }

  try {
    const { data } = await client.get('/dashboard/recent-activities')
    recentActivities.value = data
  } catch {
    recentActivities.value = []
  }
  loading.value = false
})

function activityTypeTag(type: string) {
  const map: Record<string, string> = {
    kol: 'success',
    campaign: 'primary',
    collaboration: 'warning',
    crawler: 'info',
  }
  return map[type] || 'info'
}
</script>

<template>
  <div class="dashboard" v-loading="loading">
    <el-row :gutter="20" class="stats-row">
      <el-col :xs="24" :sm="12" :lg="6">
        <MetricsCard :icon="User" label="KOL总数" :value="stats.total_kols" :trend="12" color="#409eff" />
      </el-col>
      <el-col :xs="24" :sm="12" :lg="6">
        <MetricsCard :icon="Promotion" label="进行中活动" :value="stats.active_campaigns" :trend="5" color="#67c23a" />
      </el-col>
      <el-col :xs="24" :sm="12" :lg="6">
        <MetricsCard :icon="Connection" label="待处理合作" :value="stats.pending_collaborations" :trend="-3" color="#e6a23c" />
      </el-col>
      <el-col :xs="24" :sm="12" :lg="6">
        <MetricsCard :icon="Monitor" label="爬虫任务" :value="stats.crawl_jobs" color="#909399" />
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="24">
        <el-card shadow="never">
          <template #header>
            <div class="card-header">
              <span>最近活动</span>
            </div>
          </template>
          <el-table :data="recentActivities" stripe style="width: 100%">
            <el-table-column prop="type" label="类型" width="100">
              <template #default="{ row }">
                <el-tag :type="activityTypeTag(row.type)" size="small">{{ row.type }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="description" label="描述" />
            <el-table-column prop="time" label="时间" width="180" />
          </el-table>
          <el-empty v-if="recentActivities.length === 0 && !loading" description="暂无活动记录" />
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<style scoped lang="scss">
.dashboard {
  .stats-row {
    .el-col {
      margin-bottom: 16px;
    }
  }

  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-weight: 600;
  }
}
</style>
