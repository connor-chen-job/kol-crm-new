import { defineStore } from 'pinia'
import { ref, reactive } from 'vue'
import {
  getKOLs as apiGetKOLs,
  getKOL as apiGetKOL,
  createKOL as apiCreateKOL,
  updateKOL as apiUpdateKOL,
  deleteKOL as apiDeleteKOL,
  addPlatform as apiAddPlatform,
  exportKOLs as apiExportKOLs,
} from '@/api/kol'
import type { KOL, KOLFilter, KOLCreatePayload, KOLUpdatePayload, PlatformCreatePayload } from '@/types/kol'

export const useKOLStore = defineStore('kol', () => {
  const kols = ref<KOL[]>([])
  const currentKOL = ref<KOL | null>(null)
  const loading = ref(false)
  const total = ref(0)
  const page = ref(1)
  const pageSize = ref(20)
  const filters = reactive<KOLFilter>({})

  async function fetchKOLs() {
    loading.value = true
    try {
      const { data } = await apiGetKOLs(filters, page.value, pageSize.value)
      kols.value = data.items
      total.value = data.total
    } finally {
      loading.value = false
    }
  }

  async function fetchKOL(id: number) {
    loading.value = true
    try {
      const { data } = await apiGetKOL(id)
      currentKOL.value = data
      return data
    } finally {
      loading.value = false
    }
  }

  async function createKOL(payload: KOLCreatePayload) {
    const { data } = await apiCreateKOL(payload)
    return data
  }

  async function updateKOL(id: number, payload: KOLUpdatePayload) {
    const { data } = await apiUpdateKOL(id, payload)
    currentKOL.value = data
    return data
  }

  async function deleteKOL(id: number) {
    await apiDeleteKOL(id)
    kols.value = kols.value.filter((k) => k.id !== id)
    total.value -= 1
  }

  async function addPlatform(kolId: number, payload: PlatformCreatePayload) {
    const { data } = await apiAddPlatform(kolId, payload)
    if (currentKOL.value && currentKOL.value.id === kolId) {
      currentKOL.value.platforms.push(data)
    }
    return data
  }

  async function exportKOLs() {
    const { data } = await apiExportKOLs(filters)
    const url = window.URL.createObjectURL(new Blob([data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', 'kols_export.xlsx')
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(url)
  }

  function setPage(p: number) {
    page.value = p
  }

  function setPageSize(size: number) {
    pageSize.value = size
    page.value = 1
  }

  function setFilters(f: KOLFilter) {
    Object.assign(filters, f)
    page.value = 1
  }

  function resetFilters() {
    Object.keys(filters).forEach((key) => {
      delete (filters as Record<string, unknown>)[key]
    })
    page.value = 1
  }

  return {
    kols,
    currentKOL,
    loading,
    total,
    page,
    pageSize,
    filters,
    fetchKOLs,
    fetchKOL,
    createKOL,
    updateKOL,
    deleteKOL,
    addPlatform,
    exportKOLs,
    setPage,
    setPageSize,
    setFilters,
    resetFilters,
  }
})
