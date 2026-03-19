import { defineStore } from 'pinia'
import { ref } from 'vue'
import {
  getCampaigns as apiGetCampaigns,
  getCampaign as apiGetCampaign,
  createCampaign as apiCreateCampaign,
  updateCampaign as apiUpdateCampaign,
  deleteCampaign as apiDeleteCampaign,
  getCampaignReport as apiGetReport,
} from '@/api/campaign'
import type { Campaign, CampaignCreatePayload, CampaignUpdatePayload, CampaignReport } from '@/types/campaign'

export const useCampaignStore = defineStore('campaign', () => {
  const campaigns = ref<Campaign[]>([])
  const currentCampaign = ref<Campaign | null>(null)
  const report = ref<CampaignReport | null>(null)
  const loading = ref(false)
  const total = ref(0)
  const page = ref(1)
  const pageSize = ref(20)
  const statusFilter = ref<string | undefined>(undefined)

  async function fetchCampaigns() {
    loading.value = true
    try {
      const { data } = await apiGetCampaigns(page.value, pageSize.value, statusFilter.value)
      campaigns.value = data.items
      total.value = data.total
    } finally {
      loading.value = false
    }
  }

  async function fetchCampaign(id: number) {
    loading.value = true
    try {
      const { data } = await apiGetCampaign(id)
      currentCampaign.value = data
      return data
    } finally {
      loading.value = false
    }
  }

  async function createCampaign(payload: CampaignCreatePayload) {
    const { data } = await apiCreateCampaign(payload)
    return data
  }

  async function updateCampaign(id: number, payload: CampaignUpdatePayload) {
    const { data } = await apiUpdateCampaign(id, payload)
    currentCampaign.value = data
    return data
  }

  async function deleteCampaign(id: number) {
    await apiDeleteCampaign(id)
    campaigns.value = campaigns.value.filter((c) => c.id !== id)
    total.value -= 1
  }

  async function fetchReport(id: number) {
    loading.value = true
    try {
      const { data } = await apiGetReport(id)
      report.value = data
      return data
    } finally {
      loading.value = false
    }
  }

  function setPage(p: number) {
    page.value = p
  }

  function setPageSize(size: number) {
    pageSize.value = size
    page.value = 1
  }

  return {
    campaigns,
    currentCampaign,
    report,
    loading,
    total,
    page,
    pageSize,
    statusFilter,
    fetchCampaigns,
    fetchCampaign,
    createCampaign,
    updateCampaign,
    deleteCampaign,
    fetchReport,
    setPage,
    setPageSize,
  }
})
