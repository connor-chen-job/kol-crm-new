<script setup lang="ts">
import { ref, onMounted } from 'vue'
import client from '@/api/client'
import { usePagination } from '@/composables/usePagination'

interface Affiliate {
  id: string
  name: string
  platform: string
  region: string
  commission_rate: number
  total_clicks: number
  total_conversions: number
  total_revenue: number
  status: string
  created_at: string
}

const { page, pageSize, total, handleCurrentChange, handleSizeChange } = usePagination()
const loading = ref(false)
const affiliates = ref<Affiliate[]>([])
const regionFilter = ref('')

const regionOptions = [
  { label: 'All', value: '' },
  { label: 'China', value: 'CN' },
  { label: 'US', value: 'US' },
  { label: 'Japan', value: 'JP' },
  { label: 'Korea', value: 'KR' },
  { label: 'SEA', value: 'SEA' },
  { label: 'Europe', value: 'EU' },
]

async function fetchAffiliates() {
  loading.value = true
  try {
    const params: Record<string, unknown> = {
      page: page.value,
      page_size: pageSize.value,
    }
    if (regionFilter.value) params.region = regionFilter.value
    const { data } = await client.get('/affiliates', { params })
    affiliates.value = data.items || []
    total.value = data.total || 0
  } catch {
    affiliates.value = []
  } finally {
    loading.value = false
  }
}

onMounted(() => fetchAffiliates())

function onPageChange(val: number) {
  handleCurrentChange(val)
  fetchAffiliates()
}

function onSizeChange(val: number) {
  handleSizeChange(val)
  fetchAffiliates()
}

function onRegionChange() {
  page.value = 1
  fetchAffiliates()
}

function formatCurrency(val: number): string {
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(val)
}
</script>

<template>
  <div class="affiliate-list">
    <el-card shadow="never">
      <template #header>
        <div class="card-header">
          <div class="header-left">
            <span style="font-weight: 600">Affiliate List</span>
            <el-select
              v-model="regionFilter"
              placeholder="Filter by region"
              clearable
              style="margin-left: 16px; width: 130px"
              @change="onRegionChange"
            >
              <el-option v-for="r in regionOptions" :key="r.value" :label="r.label" :value="r.value" />
            </el-select>
          </div>
        </div>
      </template>

      <el-table v-loading="loading" :data="affiliates" stripe style="width: 100%">
        <el-table-column prop="name" label="Name" min-width="180" />
        <el-table-column prop="platform" label="Platform" width="120" />
        <el-table-column prop="region" label="Region" width="80" />
        <el-table-column prop="commission_rate" label="Commission" width="100">
          <template #default="{ row }">{{ (row.commission_rate * 100).toFixed(1) }}%</template>
        </el-table-column>
        <el-table-column prop="total_clicks" label="Clicks" width="100" sortable />
        <el-table-column prop="total_conversions" label="Conversions" width="100" sortable />
        <el-table-column prop="total_revenue" label="Revenue" width="130" sortable>
          <template #default="{ row }">{{ formatCurrency(row.total_revenue) }}</template>
        </el-table-column>
        <el-table-column prop="status" label="Status" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'active' ? 'success' : 'info'" size="small">
              {{ row.status === 'active' ? 'Active' : 'Inactive' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="Created" width="120" />
      </el-table>

      <div class="pagination-wrapper">
        <el-pagination
          :current-page="page"
          :page-size="pageSize"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          background
          @current-change="onPageChange"
          @size-change="onSizeChange"
        />
      </div>
    </el-card>
  </div>
</template>

<style scoped lang="scss">
.affiliate-list {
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
