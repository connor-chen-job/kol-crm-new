<script setup lang="ts">
import { onMounted, ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useCollaborationStore } from '@/stores/collaboration'
import StatusBadge from '@/components/StatusBadge.vue'
import { CollaborationStatus } from '@/types/collaboration'
import type { Collaboration } from '@/types/collaboration'
import { ElMessage } from 'element-plus'

const router = useRouter()
const store = useCollaborationStore()
const loading = ref(false)

const columnLabels: Record<string, string> = {
  [CollaborationStatus.YET_ASSIGNED_BD]: 'Yet assigned BD',
  [CollaborationStatus.ASSIGNED_BD]: 'Assigned BD, but yet contacted',
  [CollaborationStatus.CONTACTED]: 'Contacted, but yet response',
  [CollaborationStatus.RESPONDED]: 'Responsed, negotiating',
  [CollaborationStatus.CONFIRMED]: 'Confirmed, but yet whitelisted',
  [CollaborationStatus.WHITELISTED]: 'Confirmed, whitelisted',
  [CollaborationStatus.REJECTED]: 'Rejected',
}

const columnColors: Record<string, string> = {
  [CollaborationStatus.YET_ASSIGNED_BD]: '#867461',
  [CollaborationStatus.ASSIGNED_BD]: '#855300',
  [CollaborationStatus.CONTACTED]: '#f59e0b',
  [CollaborationStatus.RESPONDED]: '#ffb95f',
  [CollaborationStatus.CONFIRMED]: '#a73a00',
  [CollaborationStatus.WHITELISTED]: '#059669',
  [CollaborationStatus.REJECTED]: '#ba1a1a',
}

// Define the next status for each (for the "Advance" button)
const nextStatusMap: Record<string, CollaborationStatus | null> = {
  [CollaborationStatus.YET_ASSIGNED_BD]: CollaborationStatus.ASSIGNED_BD,
  [CollaborationStatus.ASSIGNED_BD]: CollaborationStatus.CONTACTED,
  [CollaborationStatus.CONTACTED]: CollaborationStatus.RESPONDED,
  [CollaborationStatus.RESPONDED]: CollaborationStatus.CONFIRMED,
  [CollaborationStatus.CONFIRMED]: CollaborationStatus.WHITELISTED,
  [CollaborationStatus.WHITELISTED]: null,
  [CollaborationStatus.REJECTED]: null,
}

const statuses = Object.values(CollaborationStatus)

onMounted(async () => {
  loading.value = true
  try {
    await store.fetchCollaborations()
  } finally {
    loading.value = false
  }
})

function handleCardClick(collab: Collaboration) {
  router.push(`/collaborations/${collab.id}`)
}

async function moveToNextStatus(collab: Collaboration) {
  const next = nextStatusMap[collab.status]
  if (!next) return

  // If moving to whitelisted, go to detail page to trigger whitelist dialog
  if (next === CollaborationStatus.WHITELISTED) {
    router.push(`/collaborations/${collab.id}?action=whitelist`)
    return
  }

  try {
    await store.updateStatus(collab.id, next)
    ElMessage.success('Status updated')
  } catch {
    ElMessage.error('Update failed')
  }
}

function isThisWeek(dateStr: string): boolean {
  const d = new Date(dateStr)
  const now = new Date()
  const startOfWeek = new Date(now)
  startOfWeek.setDate(now.getDate() - now.getDay())
  startOfWeek.setHours(0, 0, 0, 0)
  return d >= startOfWeek
}

const thisWeekFollowups = computed(() => {
  return store.collaborations.filter((c) => c.updated_at && isThisWeek(c.updated_at)).length
})

const thisWeekNew = computed(() => {
  return store.collaborations.filter((c) => c.created_at && isThisWeek(c.created_at)).length
})

function formatCurrency(val: number | null): string {
  if (val === null) return '-'
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(val)
}
</script>

<template>
  <div v-loading="loading" class="font-body">
    <div class="flex items-center justify-between mb-6">
      <div class="flex items-center gap-4">
        <div>
          <p class="text-[10px] uppercase tracking-widest font-bold text-on-surface-variant mb-1">Collaborations</p>
          <h3 class="font-headline text-xl font-bold text-on-surface tracking-tight">Kanban Board</h3>
        </div>
        <div class="flex items-center gap-2">
          <div class="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-amber-50 border border-amber-200">
            <span class="material-symbols-outlined text-sm text-amber-700">update</span>
            <span class="text-xs font-semibold text-amber-800">This Week's Follow-ups: {{ thisWeekFollowups }}</span>
          </div>
          <div class="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-amber-50 border border-amber-200">
            <span class="material-symbols-outlined text-sm text-amber-700">add_circle</span>
            <span class="text-xs font-semibold text-amber-800">This Week's New: {{ thisWeekNew }}</span>
          </div>
        </div>
      </div>
      <button
        class="px-5 py-2.5 rounded-xl bg-gradient-to-r from-primary to-primary-container text-white font-semibold text-sm shadow-lg shadow-primary/20 hover:shadow-xl hover:shadow-primary/30 transition cursor-pointer flex items-center gap-2"
        @click="router.push('/collaborations/new')"
      >
        <span class="material-symbols-outlined text-lg">add</span>
        New Collab
      </button>
    </div>

    <div class="flex gap-3 overflow-x-auto pb-4">
      <div v-for="status in statuses" :key="status" class="flex-none w-[240px] bg-stone-50 rounded-xl min-h-[400px]">
        <div
          class="flex justify-between items-center px-4 py-3 bg-white rounded-t-xl border-t-[3px]"
          :style="{ borderTopColor: columnColors[status] }"
        >
          <span class="text-sm font-semibold text-on-surface">{{ columnLabels[status] }}</span>
          <span class="text-[10px] font-bold bg-stone-100 text-stone-600 px-2 py-0.5 rounded-full">
            {{ store.boardColumns[status]?.length || 0 }}
          </span>
        </div>
        <div class="p-2 flex flex-col gap-2">
          <div
            v-for="collab in store.boardColumns[status]"
            :key="collab.id"
            class="bg-white rounded-xl p-3 shadow-sm hover:shadow-md hover:scale-[1.01] transition cursor-pointer"
            @click="handleCardClick(collab)"
          >
            <div class="text-sm font-semibold text-on-surface mb-1">{{ collab.kol_name }}</div>
            <div class="text-xs text-on-surface-variant mb-2">{{ collab.campaign_name }}</div>
            <div class="flex justify-between items-center">
              <span class="text-xs text-outline">{{ formatCurrency(collab.agreed_price) }}</span>
            </div>
            <div v-if="collab.rebate_type?.length" class="mt-2 flex gap-1 flex-wrap">
              <span
                v-for="rt in collab.rebate_type"
                :key="rt"
                class="text-[10px] font-bold px-1.5 py-0.5 rounded bg-amber-100 text-amber-800"
                >{{ rt }}</span
              >
            </div>
            <div class="mt-2 text-right" @click.stop>
              <button
                v-if="nextStatusMap[status]"
                class="text-xs font-semibold text-primary hover:text-primary-container transition cursor-pointer"
                @click="moveToNextStatus(collab)"
              >
                Advance &rarr;
              </button>
            </div>
          </div>
          <el-empty v-if="!store.boardColumns[status]?.length" :image-size="40" description="No collaborations" />
        </div>
      </div>
    </div>
  </div>
</template>
