<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useCollaborationStore } from '@/stores/collaboration'
import StatusBadge from '@/components/StatusBadge.vue'
import { CollaborationStatus } from '@/types/collaboration'
import type { Collaboration } from '@/types/collaboration'
import { ElMessage } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'

const router = useRouter()
const store = useCollaborationStore()
const loading = ref(false)

const columnLabels: Record<string, string> = {
  [CollaborationStatus.IDENTIFIED]: '已识别',
  [CollaborationStatus.CONTACTED]: '已联系',
  [CollaborationStatus.NEGOTIATING]: '谈判中',
  [CollaborationStatus.AGREED]: '已达成',
  [CollaborationStatus.CONTENT_REVIEW]: '内容审核',
  [CollaborationStatus.PUBLISHED]: '已发布',
  [CollaborationStatus.PAID]: '已付款',
  [CollaborationStatus.CANCELLED]: '已取消',
}

const columnColors: Record<string, string> = {
  [CollaborationStatus.IDENTIFIED]: '#909399',
  [CollaborationStatus.CONTACTED]: '#409eff',
  [CollaborationStatus.NEGOTIATING]: '#e6a23c',
  [CollaborationStatus.AGREED]: '#409eff',
  [CollaborationStatus.CONTENT_REVIEW]: '#e6a23c',
  [CollaborationStatus.PUBLISHED]: '#67c23a',
  [CollaborationStatus.PAID]: '#67c23a',
  [CollaborationStatus.CANCELLED]: '#f56c6c',
}

const statuses = Object.values(CollaborationStatus)

onMounted(async () => {
  loading.value = true
  try {
    await store.fetchCollaborations()
  } finally {
    loading.value = false
  }
})

function handleCardClick(collab: Collaboration) {
  router.push(`/collaborations/${collab.id}`)
}

async function moveToNextStatus(collab: Collaboration) {
  const idx = statuses.indexOf(collab.status)
  if (idx < statuses.length - 1) {
    try {
      await store.updateStatus(collab.id, statuses[idx + 1])
      ElMessage.success('状态已更新')
    } catch {
      ElMessage.error('更新失败')
    }
  }
}

function formatCurrency(val: number | null): string {
  if (val === null) return '-'
  return new Intl.NumberFormat('zh-CN', { style: 'currency', currency: 'CNY' }).format(val)
}
</script>

<template>
  <div class="collaboration-board" v-loading="loading">
    <div class="board-header">
      <h3>合作看板</h3>
      <el-button type="primary" :icon="Plus" @click="router.push('/collaborations/new')">新建合作</el-button>
    </div>

    <div class="board-container">
      <div
        v-for="status in statuses"
        :key="status"
        class="board-column"
      >
        <div class="column-header" :style="{ borderTopColor: columnColors[status] }">
          <span class="column-title">{{ columnLabels[status] }}</span>
          <el-badge :value="store.boardColumns[status]?.length || 0" type="info" />
        </div>
        <div class="column-body">
          <el-card
            v-for="collab in store.boardColumns[status]"
            :key="collab.id"
            shadow="hover"
            class="collab-card"
            @click="handleCardClick(collab)"
          >
            <div class="card-kol">{{ collab.kol_name }}</div>
            <div class="card-campaign">{{ collab.campaign_name }}</div>
            <div class="card-meta">
              <span class="card-price">{{ formatCurrency(collab.agreed_price) }}</span>
            </div>
            <div class="card-actions" @click.stop>
              <el-button
                v-if="statuses.indexOf(status as CollaborationStatus) < statuses.length - 1"
                size="small"
                type="primary"
                link
                @click="moveToNextStatus(collab)"
              >
                推进 &rarr;
              </el-button>
            </div>
          </el-card>
          <el-empty
            v-if="!store.boardColumns[status]?.length"
            :image-size="40"
            description="暂无合作"
          />
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped lang="scss">
.collaboration-board {
  .board-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 16px;

    h3 {
      margin: 0;
    }
  }

  .board-container {
    display: flex;
    gap: 12px;
    overflow-x: auto;
    padding-bottom: 16px;
  }

  .board-column {
    flex: 0 0 240px;
    background: #f5f7fa;
    border-radius: 8px;
    min-height: 400px;

    .column-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 12px 16px;
      border-top: 3px solid;
      border-radius: 8px 8px 0 0;
      background: #fff;

      .column-title {
        font-weight: 600;
        font-size: 14px;
      }
    }

    .column-body {
      padding: 8px;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }
  }

  .collab-card {
    cursor: pointer;

    :deep(.el-card__body) {
      padding: 12px;
    }

    .card-kol {
      font-weight: 600;
      font-size: 14px;
      margin-bottom: 4px;
    }

    .card-campaign {
      font-size: 12px;
      color: #909399;
      margin-bottom: 8px;
    }

    .card-meta {
      display: flex;
      justify-content: space-between;
      align-items: center;

      .card-price {
        font-size: 12px;
        color: #606266;
      }
    }

    .card-actions {
      margin-top: 8px;
      text-align: right;
    }
  }
}
</style>
