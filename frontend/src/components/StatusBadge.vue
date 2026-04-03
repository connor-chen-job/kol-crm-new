<script setup lang="ts">
import { computed } from 'vue'
import { CollaborationStatus } from '@/types/collaboration'
import { useI18n } from '@/i18n'

const { t } = useI18n()

const props = defineProps<{
  status: string
}>()

const statusKeyMap: Record<string, { key: string; colors: string }> = {
  [CollaborationStatus.YET_ASSIGNED_BD]: { key: 'status.yet_assigned_bd', colors: 'bg-stone-100 text-stone-600' },
  [CollaborationStatus.ASSIGNED_BD]: { key: 'status.assigned_bd', colors: 'bg-amber-100 text-amber-800' },
  [CollaborationStatus.CONTACTED]: { key: 'status.contacted', colors: 'bg-amber-100 text-amber-800' },
  [CollaborationStatus.RESPONDED]: { key: 'status.responded', colors: 'bg-primary-fixed text-amber-900' },
  [CollaborationStatus.CONFIRMED]: {
    key: 'status.confirmed',
    colors: 'bg-secondary-fixed/30 text-secondary',
  },
  [CollaborationStatus.WHITELISTED]: { key: 'status.whitelisted', colors: 'bg-emerald-100 text-emerald-800' },
  [CollaborationStatus.REJECTED]: { key: 'status.rejected', colors: 'bg-red-100 text-red-800' },
  // Campaign statuses
  draft: { key: 'campaign.status_draft', colors: 'bg-stone-100 text-stone-600' },
  active: { key: 'campaign.status_active', colors: 'bg-amber-100 text-amber-800' },
  paused: { key: 'campaign.status_paused', colors: 'bg-secondary-fixed/30 text-secondary' },
  completed: { key: 'campaign.status_completed', colors: 'bg-primary-fixed text-primary' },
  cancelled: { key: 'campaign.status_cancelled', colors: 'bg-red-100 text-red-700' },
}

const config = computed(() => {
  const entry = statusKeyMap[props.status]
  if (entry) return { label: t(entry.key), colors: entry.colors }
  return { label: props.status, colors: 'bg-stone-100 text-stone-600' }
})
</script>

<template>
  <span :class="['inline-flex items-center px-2.5 py-1 rounded-full text-xs font-semibold', config.colors]">
    {{ config.label }}
  </span>
</template>
