<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useCampaignStore } from '@/stores/campaign'
import StatusBadge from '@/components/StatusBadge.vue'
import { ArrowLeft, DataLine } from '@element-plus/icons-vue'
import client from '@/api/client'
import type { Collaboration } from '@/types/collaboration'

const route = useRoute()
const router = useRouter()
const store = useCampaignStore()
const loading = ref(false)
const campaignId = Number(route.params.id)

const collaborations = ref<Collaboration[]>([])

onMounted(async () => {
  loading.value = true
  try {
    await store.fetchCampaign(campaignId)
    const { data } = await client.get('/collaborations', {
      params: { campaign_id: campaignId, page_size: 100 },
    })
    collaborations.value = data.items || []
  } finally {
    loading.value = false
  }
})

function formatCurrency(val: number): string {
  return new Intl.NumberFormat('zh-CN', { style: 'currency', currency: 'CNY' }).format(val)
}
</script>

<template>
  <div class="campaign-detail" v-loading="loading">
    <div class="page-actions">
      <el-button :icon="ArrowLeft" @click="router.push('/campaigns')">返回列表</el-button>
      <el-button type="primary" :icon="DataLine" @click="router.push(`/campaigns/${campaignId}/report`)">查看报告</el-button>
    </div>

    <template v-if="store.currentCampaign">
      <el-card shadow="never">
        <template #header>
          <div style="display: flex; justify-content: space-between; align-items: center">
            <h3 style="margin: 0">{{ store.currentCampaign.name }}</h3>
            <StatusBadge :status="store.currentCampaign.status" />
          </div>
        </template>
        <el-descriptions :column="2" border>
          <el-descriptions-item label="描述" :span="2">{{ store.currentCampaign.description }}</el-descriptions-item>
          <el-descriptions-item label="开始日期">{{ store.currentCampaign.start_date }}</el-descriptions-item>
          <el-descriptions-item label="结束日期">{{ store.currentCampaign.end_date }}</el-descriptions-item>
          <el-descriptions-item label="预算">{{ formatCurrency(store.currentCampaign.budget) }}</el-descriptions-item>
          <el-descriptions-item label="已花费">{{ formatCurrency(store.currentCampaign.spent) }}</el-descriptions-item>
          <el-descriptions-item label="合作数">{{ store.currentCampaign.collaboration_count }}</el-descriptions-item>
          <el-descriptions-item label="总点击">{{ store.currentCampaign.total_clicks }}</el-descriptions-item>
          <el-descriptions-item label="总转化">{{ store.currentCampaign.total_conversions }}</el-descriptions-item>
          <el-descriptions-item label="总收入">{{ formatCurrency(store.currentCampaign.total_revenue) }}</el-descriptions-item>
          <el-descriptions-item label="目标地区" :span="2">
            <el-tag v-for="r in store.currentCampaign.target_regions" :key="r" size="small" style="margin-right: 4px">{{ r }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="目标标签" :span="2">
            <el-tag v-for="t in store.currentCampaign.target_tags" :key="t" size="small" type="warning" style="margin-right: 4px">{{ t }}</el-tag>
          </el-descriptions-item>
        </el-descriptions>
      </el-card>

      <!-- Collaborations -->
      <el-card shadow="never" style="margin-top: 16px">
        <template #header><span style="font-weight: 600">关联合作</span></template>
        <el-table :data="collaborations" stripe>
          <el-table-column prop="kol_name" label="KOL" width="160" />
          <el-table-column prop="status" label="状态" width="100">
            <template #default="{ row }">
              <StatusBadge :status="row.status" />
            </template>
          </el-table-column>
          <el-table-column prop="content_type" label="内容类型" width="120" />
          <el-table-column prop="agreed_price" label="价格" width="130">
            <template #default="{ row }">
              {{ row.agreed_price ? formatCurrency(row.agreed_price) : '-' }}
            </template>
          </el-table-column>
          <el-table-column prop="publish_date" label="发布日期" width="120">
            <template #default="{ row }">{{ row.publish_date || '-' }}</template>
          </el-table-column>
          <el-table-column label="操作" width="100">
            <template #default="{ row }">
              <el-button size="small" @click="router.push(`/collaborations/${row.id}`)">详情</el-button>
            </template>
          </el-table-column>
        </el-table>
        <el-empty v-if="collaborations.length === 0" description="暂无关联合作" />
      </el-card>
    </template>
  </div>
</template>

<style scoped lang="scss">
.campaign-detail {
  .page-actions {
    margin-bottom: 16px;
  }
}
</style>
