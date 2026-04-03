<script setup lang="ts">
import { onMounted, ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useCampaignStore } from '@/stores/campaign'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { LineChart, BarChart } from 'echarts/charts'
import { TitleComponent, TooltipComponent, LegendComponent, GridComponent } from 'echarts/components'
import VChart from 'vue-echarts'
import { ArrowLeft } from '@element-plus/icons-vue'

use([CanvasRenderer, LineChart, BarChart, TitleComponent, TooltipComponent, LegendComponent, GridComponent])

import { useI18n } from '@/i18n'

const { t } = useI18n()
const route = useRoute()
const router = useRouter()
const store = useCampaignStore()
const loading = ref(false)
const campaignId = route.params.id as string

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
    title: { text: t('campaign.daily_trends'), left: 'center' },
    tooltip: { trigger: 'axis' },
    legend: { bottom: 0, data: [t('campaign.clicks'), t('campaign.conversions'), t('campaign.revenue')] },
    grid: { left: '3%', right: '4%', bottom: '15%', containLabel: true },
    xAxis: { type: 'category', data: dates },
    yAxis: [
      { type: 'value', name: t('campaign.count') },
      { type: 'value', name: t('campaign.revenue'), position: 'right' },
    ],
    series: [
      {
        name: t('campaign.clicks'),
        type: 'line',
        data: store.report.daily_metrics.map((d) => d.clicks),
        smooth: true,
      },
      {
        name: t('campaign.conversions'),
        type: 'line',
        data: store.report.daily_metrics.map((d) => d.conversions),
        smooth: true,
      },
      {
        name: t('campaign.revenue'),
        type: 'bar',
        yAxisIndex: 1,
        data: store.report.daily_metrics.map((d) => d.revenue),
      },
    ],
  }
})

function formatCurrency(val: number): string {
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(val)
}
</script>

<template>
  <div v-loading="loading" class="campaign-report">
    <div class="page-actions">
      <el-button :icon="ArrowLeft" @click="router.push(`/campaigns/${campaignId}`)">{{
        t('campaign.back_to_details')
      }}</el-button>
    </div>

    <template v-if="store.report">
      <!-- Summary -->
      <el-row :gutter="20" class="summary-row">
        <el-col :span="6">
          <el-statistic :title="t('campaign.total_clicks')" :value="store.report.total_clicks" />
        </el-col>
        <el-col :span="6">
          <el-statistic :title="t('campaign.total_conversions')" :value="store.report.total_conversions" />
        </el-col>
        <el-col :span="6">
          <el-statistic
            :title="t('campaign.total_revenue')"
            :value="store.report.total_revenue"
            prefix="$"
            :precision="2"
          />
        </el-col>
        <el-col :span="6">
          <el-statistic :title="t('campaign.roi')" :value="store.report.roi" suffix="%" :precision="1" />
        </el-col>
      </el-row>

      <!-- Daily Metrics Chart -->
      <el-card shadow="never" style="margin-top: 20px">
        <VChart :option="dailyChartOption" style="height: 400px; width: 100%" autoresize />
      </el-card>

      <!-- Daily Metrics Table -->
      <el-card shadow="never" style="margin-top: 16px">
        <template #header
          ><span style="font-weight: 600">{{ t('campaign.daily_data') }}</span></template
        >
        <el-table :data="store.report.daily_metrics" stripe>
          <el-table-column prop="date" :label="t('campaign.col_date')" width="120" />
          <el-table-column prop="clicks" :label="t('campaign.clicks')" width="100" sortable />
          <el-table-column prop="conversions" :label="t('campaign.conversions')" width="100" sortable />
          <el-table-column prop="revenue" :label="t('campaign.revenue')" width="130" sortable>
            <template #default="{ row }">{{ formatCurrency(row.revenue) }}</template>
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
