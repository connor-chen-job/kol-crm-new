<script setup lang="ts">
import { ref, onMounted } from 'vue'
import client from '@/api/client'
import { ElMessage } from 'element-plus'
import { VideoPlay, Refresh } from '@element-plus/icons-vue'

interface CrawlJob {
  id: string
  platform: string
  status: string
  params: Record<string, unknown>
  results_count: number
  error_message: string | null
  started_at: string | null
  completed_at: string | null
  created_at: string
}

const loading = ref(false)
const jobs = ref<CrawlJob[]>([])
const submitting = ref(false)

const crawlForm = ref({
  platform: '',
  keyword: '',
  max_results: 50,
  region: '',
})

const platformOptions = [
  { label: 'YouTube', value: 'youtube' },
  { label: 'Instagram', value: 'instagram' },
  { label: 'TikTok', value: 'tiktok' },
  { label: 'Bilibili', value: 'bilibili' },
  { label: '小红书', value: 'xiaohongshu' },
  { label: '抖音', value: 'douyin' },
]

async function fetchJobs() {
  loading.value = true
  try {
    const { data } = await client.get('/crawler/jobs', { params: { page_size: 50 } })
    jobs.value = data.items || data || []
  } catch {
    jobs.value = []
  } finally {
    loading.value = false
  }
}

async function triggerCrawl() {
  if (!crawlForm.value.platform) {
    ElMessage.warning('请选择平台')
    return
  }
  submitting.value = true
  try {
    await client.post('/crawler/jobs', {
      platform: crawlForm.value.platform,
      params: {
        keyword: crawlForm.value.keyword,
        max_results: crawlForm.value.max_results,
        region: crawlForm.value.region,
      },
    })
    ElMessage.success('爬虫任务已创建')
    crawlForm.value = { platform: '', keyword: '', max_results: 50, region: '' }
    await fetchJobs()
  } catch (err: any) {
    ElMessage.error(err.response?.data?.detail || '创建任务失败')
  } finally {
    submitting.value = false
  }
}

function statusType(status: string): 'success' | 'warning' | 'danger' | 'info' | 'primary' {
  const map: Record<string, 'success' | 'warning' | 'danger' | 'info' | 'primary'> = {
    pending: 'info',
    running: 'primary',
    completed: 'success',
    failed: 'danger',
    cancelled: 'warning',
  }
  return map[status] || 'info'
}

function statusLabel(status: string): string {
  const map: Record<string, string> = {
    pending: '等待中',
    running: '运行中',
    completed: '已完成',
    failed: '失败',
    cancelled: '已取消',
  }
  return map[status] || status
}

onMounted(() => fetchJobs())
</script>

<template>
  <div class="crawler-dashboard">
    <!-- Trigger Crawl Form -->
    <el-card shadow="never" style="margin-bottom: 16px">
      <template #header><span style="font-weight: 600">创建爬虫任务</span></template>
      <el-form :model="crawlForm" inline>
        <el-form-item label="平台">
          <el-select v-model="crawlForm.platform" placeholder="选择平台" style="width: 150px">
            <el-option v-for="p in platformOptions" :key="p.value" :label="p.label" :value="p.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="关键词">
          <el-input v-model="crawlForm.keyword" placeholder="搜索关键词" style="width: 200px" />
        </el-form-item>
        <el-form-item label="最大结果">
          <el-input-number v-model="crawlForm.max_results" :min="10" :max="500" :step="10" style="width: 130px" />
        </el-form-item>
        <el-form-item label="地区">
          <el-input v-model="crawlForm.region" placeholder="地区代码" style="width: 100px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :icon="VideoPlay" :loading="submitting" @click="triggerCrawl">
            启动任务
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- Job List -->
    <el-card shadow="never">
      <template #header>
        <div style="display: flex; justify-content: space-between; align-items: center">
          <span style="font-weight: 600">任务列表</span>
          <el-button :icon="Refresh" circle @click="fetchJobs" />
        </div>
      </template>

      <el-table v-loading="loading" :data="jobs" stripe style="width: 100%">
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="platform" label="平台" width="120" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusType(row.status)" size="small">{{ statusLabel(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="params" label="参数" min-width="200">
          <template #default="{ row }">
            <el-text size="small" truncated>{{ JSON.stringify(row.params) }}</el-text>
          </template>
        </el-table-column>
        <el-table-column prop="results_count" label="结果数" width="80" />
        <el-table-column prop="error_message" label="错误" min-width="150">
          <template #default="{ row }">
            <el-text v-if="row.error_message" type="danger" size="small" truncated>{{ row.error_message }}</el-text>
            <span v-else class="text-muted">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="started_at" label="开始时间" width="160" />
        <el-table-column prop="completed_at" label="完成时间" width="160" />
      </el-table>

      <el-empty v-if="jobs.length === 0 && !loading" description="暂无爬虫任务" />
    </el-card>
  </div>
</template>

<style scoped lang="scss">
.crawler-dashboard {
  .text-muted {
    color: #c0c4cc;
  }
}
</style>
