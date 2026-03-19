<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useKOLStore } from '@/stores/kol'
import StatusBadge from '@/components/StatusBadge.vue'
import { Edit, ArrowLeft } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const kolStore = useKOLStore()
const loading = ref(false)

const kolId = Number(route.params.id)

onMounted(async () => {
  loading.value = true
  try {
    await kolStore.fetchKOL(kolId)
  } finally {
    loading.value = false
  }
})

const kol = kolStore.currentKOL

function formatNumber(num: number): string {
  if (num >= 1_000_000) return (num / 1_000_000).toFixed(1) + 'M'
  if (num >= 1_000) return (num / 1_000).toFixed(1) + 'K'
  return String(num)
}

function scoreColor(score: number | null): string {
  if (score === null) return '#c0c4cc'
  if (score >= 80) return '#67c23a'
  if (score >= 60) return '#e6a23c'
  return '#f56c6c'
}
</script>

<template>
  <div class="kol-detail" v-loading="loading">
    <div class="page-actions">
      <el-button :icon="ArrowLeft" @click="router.push('/kols')">返回列表</el-button>
      <el-button type="primary" :icon="Edit" @click="router.push(`/kols/${kolId}/edit`)">编辑</el-button>
    </div>

    <template v-if="kolStore.currentKOL">
      <!-- Profile Card -->
      <el-card shadow="never" class="profile-card">
        <el-row :gutter="24">
          <el-col :span="16">
            <h2 style="margin: 0 0 12px">{{ kolStore.currentKOL.name }}</h2>
            <el-descriptions :column="2" border>
              <el-descriptions-item label="地区">{{ kolStore.currentKOL.region }}</el-descriptions-item>
              <el-descriptions-item label="语言">{{ kolStore.currentKOL.language }}</el-descriptions-item>
              <el-descriptions-item label="来源">
                <el-tag size="small" type="info">{{ kolStore.currentKOL.source }}</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="状态">
                <el-tag :type="kolStore.currentKOL.is_active ? 'success' : 'danger'" size="small">
                  {{ kolStore.currentKOL.is_active ? '活跃' : '非活跃' }}
                </el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="总粉丝">{{ formatNumber(kolStore.currentKOL.total_followers) }}</el-descriptions-item>
              <el-descriptions-item label="平均互动率">{{ (kolStore.currentKOL.avg_engagement_rate * 100).toFixed(2) }}%</el-descriptions-item>
              <el-descriptions-item label="标签" :span="2">
                <el-tag v-for="tag in kolStore.currentKOL.tags" :key="tag" size="small" style="margin-right: 4px">{{ tag }}</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="备注" :span="2">{{ kolStore.currentKOL.notes || '-' }}</el-descriptions-item>
            </el-descriptions>
          </el-col>
          <el-col :span="8" class="score-section">
            <div class="quality-score">
              <el-progress
                type="dashboard"
                :percentage="kolStore.currentKOL.quality_score || 0"
                :color="scoreColor(kolStore.currentKOL.quality_score)"
                :width="140"
              >
                <template #default="{ percentage }">
                  <span class="score-value">{{ percentage }}</span>
                  <span class="score-label">质量分</span>
                </template>
              </el-progress>
            </div>
          </el-col>
        </el-row>
      </el-card>

      <!-- Contact Info -->
      <el-card shadow="never" style="margin-top: 16px" v-if="Object.keys(kolStore.currentKOL.contact_info || {}).length">
        <template #header><span class="section-title">联系信息</span></template>
        <el-descriptions :column="2" border>
          <el-descriptions-item
            v-for="(value, key) in kolStore.currentKOL.contact_info"
            :key="key"
            :label="String(key)"
          >
            {{ value }}
          </el-descriptions-item>
        </el-descriptions>
      </el-card>

      <!-- Pricing Info -->
      <el-card shadow="never" style="margin-top: 16px" v-if="Object.keys(kolStore.currentKOL.pricing || {}).length">
        <template #header><span class="section-title">报价信息</span></template>
        <el-descriptions :column="2" border>
          <el-descriptions-item
            v-for="(value, key) in kolStore.currentKOL.pricing"
            :key="key"
            :label="String(key)"
          >
            {{ value }}
          </el-descriptions-item>
        </el-descriptions>
      </el-card>

      <!-- Platform Accounts -->
      <el-card shadow="never" style="margin-top: 16px">
        <template #header><span class="section-title">平台账号</span></template>
        <el-table :data="kolStore.currentKOL.platforms" stripe>
          <el-table-column prop="platform" label="平台" width="120" />
          <el-table-column prop="username" label="用户名" width="160" />
          <el-table-column prop="followers" label="粉丝数" width="120">
            <template #default="{ row }">{{ formatNumber(row.followers) }}</template>
          </el-table-column>
          <el-table-column prop="engagement_rate" label="互动率" width="100">
            <template #default="{ row }">{{ (row.engagement_rate * 100).toFixed(2) }}%</template>
          </el-table-column>
          <el-table-column prop="avg_views" label="平均浏览" width="120">
            <template #default="{ row }">{{ formatNumber(row.avg_views) }}</template>
          </el-table-column>
          <el-table-column prop="content_tags" label="内容标签">
            <template #default="{ row }">
              <el-tag v-for="tag in (row.content_tags || []).slice(0, 5)" :key="tag" size="small" style="margin-right: 4px">{{ tag }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="url" label="链接" width="80">
            <template #default="{ row }">
              <el-link v-if="row.url" :href="row.url" target="_blank" type="primary">访问</el-link>
            </template>
          </el-table-column>
        </el-table>
        <el-empty v-if="kolStore.currentKOL.platforms.length === 0" description="暂无平台账号" />
      </el-card>
    </template>
  </div>
</template>

<style scoped lang="scss">
.kol-detail {
  .page-actions {
    margin-bottom: 16px;
  }

  .section-title {
    font-weight: 600;
  }

  .score-section {
    display: flex;
    justify-content: center;
    align-items: center;
  }

  .quality-score {
    text-align: center;

    .score-value {
      display: block;
      font-size: 28px;
      font-weight: 700;
    }

    .score-label {
      display: block;
      font-size: 12px;
      color: #909399;
    }
  }
}
</style>
