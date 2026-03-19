<script setup lang="ts">
import { onMounted, ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useCampaignStore } from '@/stores/campaign'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { LineChart, BarChart } from 'echarts/charts'
import {
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent,
} from 'echarts/components'
import VChart from 'vue-echarts'
import { ArrowLeft } from '@element-plus/icons-vue'

use([CanvasRenderer, LineChart, BarChart, TitleComponent, TooltipComponent, LegendComponent, GridComponent])

const route = useRoute()
const router = useRouter()
const store = useCampaignStore()
const loading = ref(false)
const campaignId = Number(route.params.id)

onMounted(async () => {
  loading.value = true
  try {
    await store.fetchReport(campaignId)
  } finally {
    loading.value = false
  }
})

const dailyChartOption = computed(() => {
  if (!store.report?.daily_metrics) return {}
  const dates = store.report.daily_metrics.map((d) => d.date)
  return {
    title: { text: '每日趋势', left: 'center' },
    tooltip: { trigger: 'axis' },
    legend: { bottom: 0, data: ['点击', '转化', '收入'] },
    grid: { left: '3%', right: '4%', bottom: '15%', containLabel: true },
    xAxis: { type: 'category', data: dates },
    yAxis: [
      { type: 'value', name: '数量' },
      { type: 'value', name: '收入', position: 'right' },
    ],
    series: [
      {
        name: '点击',
        type: 'line',
        data: store.report.daily_metrics.map((d) => d.clicks),
        smooth: true,
      },
      {
        name: '转化',
        type: 'line',
        data: store.report.daily_metrics.map((d) => d.conversions),
        smooth: true,
      },
      {
        name: '收入',
        type: 'bar',
        yAxisIndex: 1,
        data: store.report.daily_metrics.map((d) => d.revenue),
      },
    ],
  }
})

function formatCurrency(val: number): string {
  return new Intl.NumberFormat('zh-CN', { style: 'currency', currency: 'CNY' }).format(val)
}
</script>

<template>
  <div class="campaign-report" v-loading="loading">
    <div class="page-actions">
      <el-button :icon="ArrowLeft" @click="router.push(`/campaigns/${campaignId}`)">返回详情</el-button>
    </div>

    <template v-if="store.report">
      <!-- Summary -->
      <el-row :gutter="20" class="summary-row">
        <el-col :span="6">
          <el-statistic title="总点击" :value="store.report.total_clicks" />
        </el-col>
        <el-col :span="6">
          <el-statistic title="总转化" :value="store.report.total_conversions" />
        </el-col>
        <el-col :span="6">
          <el-statistic title="总收入" :value="store.report.total_revenue" prefix="¥" :precision="2" />
        </el-col>
        <el-col :span="6">
          <el-statistic title="ROI" :value="store.report.roi" suffix="%" :precision="1" />
        </el-col>
      </el-row>

      <!-- Daily Metrics Chart -->
      <el-card shadow="never" style="margin-top: 20px">
        <VChart :option="dailyChartOption" style="height: 400px; width: 100%" autoresize />
      </el-card>

      <!-- Link Performance Table -->
      <el-card shadow="never" style="margin-top: 16px">
        <template #header><span style="font-weight: 600">链接效果</span></template>
        <el-table :data="store.report.links" stripe>
          <el-table-column prop="url" label="链接" min-width="250">
            <template #default="{ row }">
              <el-link :href="row.url" target="_blank" type="primary">{{ row.url }}</el-link>
            </template>
          </el-table-column>
          <el-table-column prop="platform" label="平台" width="100" />
          <el-table-column prop="clicks" label="点击" width="100" sortable />
          <el-table-column prop="conversions" label="转化" width="100" sortable />
          <el-table-column prop="revenue" label="收入" width="130" sortable>
            <template #default="{ row }">{{ formatCurrency(row.revenue) }}</template>
          </el-table-column>
          <el-table-column prop="conversion_rate" label="转化率" width="100">
            <template #default="{ row }">{{ (row.conversion_rate * 100).toFixed(2) }}%</template>
          </el-table-column>
          <el-table-column prop="cost_per_click" label="CPC" width="100">
            <template #default="{ row }">{{ formatCurrency(row.cost_per_click) }}</template>
          </el-table-column>
        </el-table>
      </el-card>
    </template>
  </div>
</template>

<style scoped lang="scss">
.campaign-report {
  .page-actions {
    margin-bottom: 16px;
  }

  .summary-row {
    .el-col {
      text-align: center;
    }
  }
}
</style>
