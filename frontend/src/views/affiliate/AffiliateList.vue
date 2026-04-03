<script setup lang="ts">
import { ref, onMounted } from 'vue'
import client from '@/api/client'
import { usePagination } from '@/composables/usePagination'
import { useI18n } from '@/i18n'

const { t } = useI18n()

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
            <span style="font-weight: 600">{{ t('affiliate.title') }}</span>
            <el-select
              v-model="regionFilter"
              :placeholder="t('affiliate.filter_region')"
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
        <el-table-column prop="name" :label="t('affiliate.col_name')" min-width="180" />
        <el-table-column prop="platform" :label="t('affiliate.col_platform')" width="120" />
        <el-table-column prop="region" :label="t('affiliate.col_region')" width="80" />
        <el-table-column prop="commission_rate" :label="t('affiliate.col_commission')" width="100">
          <template #default="{ row }">{{ (row.commission_rate * 100).toFixed(1) }}%</template>
        </el-table-column>
        <el-table-column prop="total_clicks" :label="t('affiliate.col_clicks')" width="100" sortable />
        <el-table-column prop="total_conversions" :label="t('affiliate.col_conversions')" width="100" sortable />
        <el-table-column prop="total_revenue" :label="t('affiliate.col_revenue')" width="130" sortable>
          <template #default="{ row }">{{ formatCurrency(row.total_revenue) }}</template>
        </el-table-column>
        <el-table-column prop="status" :label="t('affiliate.col_status')" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'active' ? 'success' : 'info'" size="small">
              {{ row.status === 'active' ? t('affiliate.active') : t('affiliate.inactive') }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" :label="t('affiliate.col_created')" width="120" />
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
