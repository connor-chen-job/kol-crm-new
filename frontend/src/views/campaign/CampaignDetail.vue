<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useCampaignStore } from '@/stores/campaign'
import StatusBadge from '@/components/StatusBadge.vue'
import { ArrowLeft, DataLine } from '@element-plus/icons-vue'
import client from '@/api/client'
import type { Collaboration } from '@/types/collaboration'

import { useI18n } from '@/i18n'

const { t } = useI18n()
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
      <el-button :icon="ArrowLeft" @click="router.push('/campaigns')">{{ t('campaign.back_to_list') }}</el-button>
      <el-button type="primary" :icon="DataLine" @click="router.push(`/campaigns/${campaignId}/report`)">{{
        t('campaign.view_report')
      }}</el-button>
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
          <el-descriptions-item :label="t('campaign.description')" :span="2">{{
            store.currentCampaign.description
          }}</el-descriptions-item>
          <el-descriptions-item :label="t('campaign.start_date')">{{
            store.currentCampaign.start_date
          }}</el-descriptions-item>
          <el-descriptions-item :label="t('campaign.end_date')">{{
            store.currentCampaign.end_date
          }}</el-descriptions-item>
          <el-descriptions-item :label="t('campaign.budget')">{{
            formatCurrency(store.currentCampaign.budget)
          }}</el-descriptions-item>
          <el-descriptions-item :label="t('campaign.collaborations')">{{
            store.currentCampaign.collaboration_count
          }}</el-descriptions-item>
        </el-descriptions>
      </el-card>

      <!-- Collaborations -->
      <el-card shadow="never" style="margin-top: 16px">
        <template #header
          ><span style="font-weight: 600">{{ t('campaign.related_collabs') }}</span></template
        >
        <el-table :data="collaborations" stripe>
          <el-table-column prop="kol_name" :label="t('campaign.col_kol')" width="160" />
          <el-table-column prop="status" :label="t('campaign.col_status')" width="100">
            <template #default="{ row }">
              <StatusBadge :status="row.status" />
            </template>
          </el-table-column>
          <el-table-column prop="agreed_price" :label="t('campaign.col_price')" width="130">
            <template #default="{ row }">
              {{ row.agreed_price ? formatCurrency(row.agreed_price) : '-' }}
            </template>
          </el-table-column>
          <el-table-column prop="publish_deadline" :label="t('campaign.col_deadline')" width="120">
            <template #default="{ row }">{{ row.publish_deadline || '-' }}</template>
          </el-table-column>
          <el-table-column :label="t('campaign.col_actions')" width="100">
            <template #default="{ row }">
              <el-button size="small" @click="router.push(`/collaborations/${row.id}`)">{{
                t('campaign.details')
              }}</el-button>
            </template>
          </el-table-column>
        </el-table>
        <el-empty v-if="collaborations.length === 0" :description="t('campaign.no_related')" />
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
