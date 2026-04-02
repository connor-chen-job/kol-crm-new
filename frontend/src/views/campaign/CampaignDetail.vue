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
const campaignId = route.params.id as string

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
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(val)
}
</script>

<template>
  <div v-loading="loading" class="campaign-detail">
    <div class="page-actions">
      <el-button :icon="ArrowLeft" @click="router.push('/campaigns')">Back to List</el-button>
      <el-button type="primary" :icon="DataLine" @click="router.push(`/campaigns/${campaignId}/report`)"
        >View Report</el-button
      >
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
          <el-descriptions-item label="Description" :span="2">{{
            store.currentCampaign.description
          }}</el-descriptions-item>
          <el-descriptions-item label="Start Date">{{ store.currentCampaign.start_date }}</el-descriptions-item>
          <el-descriptions-item label="End Date">{{ store.currentCampaign.end_date }}</el-descriptions-item>
          <el-descriptions-item label="Budget">{{ formatCurrency(store.currentCampaign.budget) }}</el-descriptions-item>
          <el-descriptions-item label="Collaborations">{{
            store.currentCampaign.collaboration_count
          }}</el-descriptions-item>
        </el-descriptions>
      </el-card>

      <!-- Collaborations -->
      <el-card shadow="never" style="margin-top: 16px">
        <template #header><span style="font-weight: 600">Related Collaborations</span></template>
        <el-table :data="collaborations" stripe>
          <el-table-column prop="kol_name" label="KOL" width="160" />
          <el-table-column prop="status" label="Status" width="100">
            <template #default="{ row }">
              <StatusBadge :status="row.status" />
            </template>
          </el-table-column>
          <el-table-column prop="agreed_price" label="Price" width="130">
            <template #default="{ row }">
              {{ row.agreed_price ? formatCurrency(row.agreed_price) : '-' }}
            </template>
          </el-table-column>
          <el-table-column prop="publish_deadline" label="Deadline" width="120">
            <template #default="{ row }">{{ row.publish_deadline || '-' }}</template>
          </el-table-column>
          <el-table-column label="Actions" width="100">
            <template #default="{ row }">
              <el-button size="small" @click="router.push(`/collaborations/${row.id}`)">Details</el-button>
            </template>
          </el-table-column>
        </el-table>
        <el-empty v-if="collaborations.length === 0" description="No related collaborations" />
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
