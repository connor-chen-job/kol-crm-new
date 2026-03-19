import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import {
  getCollaborations as apiGetCollaborations,
  getCollaboration as apiGetCollaboration,
  createCollaboration as apiCreateCollaboration,
  updateCollaboration as apiUpdateCollaboration,
  deleteCollaboration as apiDeleteCollaboration,
  updateCollaborationStatus as apiUpdateStatus,
  addCollaborationLink as apiAddLink,
  getCollaborationLinks as apiGetLinks,
} from '@/api/collaboration'
import type {
  Collaboration,
  CollaborationCreatePayload,
  CollaborationUpdatePayload,
  CollaborationLinkPayload,
  CollaborationLink,
} from '@/types/collaboration'
import { CollaborationStatus } from '@/types/collaboration'

export const useCollaborationStore = defineStore('collaboration', () => {
  const collaborations = ref<Collaboration[]>([])
  const currentCollaboration = ref<Collaboration | null>(null)
  const loading = ref(false)
  const total = ref(0)
  const page = ref(1)
  const pageSize = ref(100) // Larger page for board view
  const statusFilter = ref<string | undefined>(undefined)
  const campaignFilter = ref<number | undefined>(undefined)

  const boardColumns = computed(() => {
    const columns: Record<string, Collaboration[]> = {}
    for (const status of Object.values(CollaborationStatus)) {
      columns[status] = collaborations.value.filter((c) => c.status === status)
    }
    return columns
  })

  async function fetchCollaborations() {
    loading.value = true
    try {
      const { data } = await apiGetCollaborations(
        page.value,
        pageSize.value,
        statusFilter.value,
        campaignFilter.value,
      )
      collaborations.value = data.items
      total.value = data.total
    } finally {
      loading.value = false
    }
  }

  async function fetchCollaboration(id: number) {
    loading.value = true
    try {
      const { data } = await apiGetCollaboration(id)
      currentCollaboration.value = data
      return data
    } finally {
      loading.value = false
    }
  }

  async function createCollaboration(payload: CollaborationCreatePayload) {
    const { data } = await apiCreateCollaboration(payload)
    collaborations.value.push(data)
    return data
  }

  async function updateCollaboration(id: number, payload: CollaborationUpdatePayload) {
    const { data } = await apiUpdateCollaboration(id, payload)
    currentCollaboration.value = data
    const idx = collaborations.value.findIndex((c) => c.id === id)
    if (idx !== -1) {
      collaborations.value[idx] = data
    }
    return data
  }

  async function deleteCollaboration(id: number) {
    await apiDeleteCollaboration(id)
    collaborations.value = collaborations.value.filter((c) => c.id !== id)
    total.value -= 1
  }

  async function updateStatus(id: number, status: CollaborationStatus) {
    const { data } = await apiUpdateStatus(id, status)
    const idx = collaborations.value.findIndex((c) => c.id === id)
    if (idx !== -1) {
      collaborations.value[idx] = data
    }
    if (currentCollaboration.value?.id === id) {
      currentCollaboration.value = data
    }
    return data
  }

  async function addLink(id: number, payload: CollaborationLinkPayload) {
    const { data } = await apiAddLink(id, payload)
    if (currentCollaboration.value?.id === id) {
      currentCollaboration.value.links.push(data)
    }
    return data
  }

  async function getLinks(id: number): Promise<CollaborationLink[]> {
    const { data } = await apiGetLinks(id)
    return data
  }

  return {
    collaborations,
    currentCollaboration,
    loading,
    total,
    page,
    pageSize,
    statusFilter,
    campaignFilter,
    boardColumns,
    fetchCollaborations,
    fetchCollaboration,
    createCollaboration,
    updateCollaboration,
    deleteCollaboration,
    updateStatus,
    addLink,
    getLinks,
  }
})
