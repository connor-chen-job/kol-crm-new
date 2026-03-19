<script setup lang="ts">
import { onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useKOLStore } from '@/stores/kol'
import KOLFilterPanel from '@/components/KOLFilterPanel.vue'
import type { KOLFilter } from '@/types/kol'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Download } from '@element-plus/icons-vue'

const router = useRouter()
const kolStore = useKOLStore()

onMounted(() => {
  kolStore.fetchKOLs()
})

watch(
  () => [kolStore.page, kolStore.pageSize],
  () => kolStore.fetchKOLs(),
)

function handleFilterChange(filters: KOLFilter) {
  kolStore.setFilters(filters)
  kolStore.fetchKOLs()
}

function handleFilterReset() {
  kolStore.resetFilters()
  kolStore.fetchKOLs()
}

function handleView(id: number) {
  router.push(`/kols/${id}`)
}

function handleEdit(id: number) {
  router.push(`/kols/${id}/edit`)
}

async function handleDelete(id: number) {
  await ElMessageBox.confirm('确认删除该KOL？', '提示', { type: 'warning' })
  try {
    await kolStore.deleteKOL(id)
    ElMessage.success('删除成功')
  } catch {
    ElMessage.error('删除失败')
  }
}

async function handleExport() {
  try {
    await kolStore.exportKOLs()
    ElMessage.success('导出成功')
  } catch {
    ElMessage.error('导出失败')
  }
}

function formatNumber(num: number): string {
  if (num >= 1_000_000) return (num / 1_000_000).toFixed(1) + 'M'
  if (num >= 1_000) return (num / 1_000).toFixed(1) + 'K'
  return String(num)
}
</script>

<template>
  <div class="kol-list">
    <KOLFilterPanel @filter-change="handleFilterChange" @reset="handleFilterReset" />

    <el-card shadow="never">
      <template #header>
        <div class="card-header">
          <span>KOL列表</span>
          <div>
            <el-button type="primary" :icon="Plus" @click="router.push('/kols/new')">新建KOL</el-button>
            <el-button :icon="Download" @click="handleExport">导出</el-button>
          </div>
        </div>
      </template>

      <el-table
        v-loading="kolStore.loading"
        :data="kolStore.kols"
        stripe
        style="width: 100%"
      >
        <el-table-column prop="name" label="名称" min-width="150">
          <template #default="{ row }">
            <el-link type="primary" @click="handleView(row.id)">{{ row.name }}</el-link>
          </template>
        </el-table-column>
        <el-table-column prop="region" label="地区" width="80" />
        <el-table-column prop="total_followers" label="粉丝数" width="120" sortable>
          <template #default="{ row }">
            {{ formatNumber(row.total_followers) }}
          </template>
        </el-table-column>
        <el-table-column prop="avg_engagement_rate" label="互动率" width="100" sortable>
          <template #default="{ row }">
            {{ (row.avg_engagement_rate * 100).toFixed(2) }}%
          </template>
        </el-table-column>
        <el-table-column prop="quality_score" label="质量分" width="100" sortable>
          <template #default="{ row }">
            <el-tag v-if="row.quality_score !== null" :type="row.quality_score >= 80 ? 'success' : row.quality_score >= 60 ? 'warning' : 'danger'" size="small">
              {{ row.quality_score }}
            </el-tag>
            <span v-else class="text-muted">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="source" label="来源" width="100">
          <template #default="{ row }">
            <el-tag size="small" type="info">{{ row.source }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="tags" label="标签" min-width="180">
          <template #default="{ row }">
            <el-tag v-for="tag in (row.tags || []).slice(0, 3)" :key="tag" size="small" style="margin-right: 4px">
              {{ tag }}
            </el-tag>
            <el-tag v-if="row.tags && row.tags.length > 3" size="small" type="info">+{{ row.tags.length - 3 }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="handleView(row.id)">查看</el-button>
            <el-button size="small" type="primary" @click="handleEdit(row.id)">编辑</el-button>
            <el-button size="small" type="danger" @click="handleDelete(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="kolStore.page"
          v-model:page-size="kolStore.pageSize"
          :total="kolStore.total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          background
        />
      </div>
    </el-card>
  </div>
</template>

<style scoped lang="scss">
.kol-list {
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-weight: 600;
  }

  .pagination-wrapper {
    display: flex;
    justify-content: flex-end;
    margin-top: 16px;
  }

  .text-muted {
    color: #c0c4cc;
  }
}
</style>
