<script setup lang="ts">
import { computed } from 'vue'
import { CollaborationStatus } from '@/types/collaboration'
import { useI18n } from '@/i18n'

const { t } = useI18n()

const props = defineProps<{
  status: string
  full?: boolean
}>()

const statusKeyMap: Record<string, { key: string; shortKey: string; colors: string }> = {
  [CollaborationStatus.YET_ASSIGNED_BD]: {
    key: 'status.yet_assigned_bd',
    shortKey: 'status.short.yet_assigned_bd',
    colors: 'bg-stone-100 text-stone-600',
  },
  [CollaborationStatus.ASSIGNED_BD]: {
    key: 'status.assigned_bd',
    shortKey: 'status.short.assigned_bd',
    colors: 'bg-amber-100 text-amber-800',
  },
  [CollaborationStatus.CONTACTED]: {
    key: 'status.contacted',
    shortKey: 'status.short.contacted',
    colors: 'bg-amber-100 text-amber-800',
  },
  [CollaborationStatus.RESPONDED]: {
    key: 'status.responded',
    shortKey: 'status.short.responded',
    colors: 'bg-primary-fixed text-amber-900',
  },
  [CollaborationStatus.CONFIRMED]: {
    key: 'status.confirmed',
    shortKey: 'status.short.confirmed',
    colors: 'bg-secondary-fixed/30 text-secondary',
  },
  [CollaborationStatus.WHITELISTED]: {
    key: 'status.whitelisted',
    shortKey: 'status.short.whitelisted',
    colors: 'bg-emerald-100 text-emerald-800',
  },
  [CollaborationStatus.REJECTED]: {
    key: 'status.rejected',
    shortKey: 'status.short.rejected',
    colors: 'bg-red-100 text-red-800',
  },
  // Campaign statuses (no short variant needed)
  draft: { key: 'campaign.status_draft', shortKey: 'campaign.status_draft', colors: 'bg-stone-100 text-stone-600' },
  active: {
    key: 'campaign.status_active',
    shortKey: 'campaign.status_active',
    colors: 'bg-amber-100 text-amber-800',
  },
  paused: {
    key: 'campaign.status_paused',
    shortKey: 'campaign.status_paused',
    colors: 'bg-secondary-fixed/30 text-secondary',
  },
  completed: {
    key: 'campaign.status_completed',
    shortKey: 'campaign.status_completed',
    colors: 'bg-primary-fixed text-primary',
  },
  cancelled: {
    key: 'campaign.status_cancelled',
    shortKey: 'campaign.status_cancelled',
    colors: 'bg-red-100 text-red-700',
  },
}

const config = computed(() => {
  const entry = statusKeyMap[props.status]
  if (entry) {
    return {
      label: props.full ? t(entry.key) : t(entry.shortKey),
      tooltip: t(entry.key),
      colors: entry.colors,
    }
  }
  return { label: props.status, tooltip: props.status, colors: 'bg-stone-100 text-stone-600' }
})
</script>

<template>
  <span
    :class="['inline-flex items-center px-2.5 py-1 rounded-full text-xs font-semibold cursor-default', config.colors]"
    :title="config.tooltip"
  >
    {{ config.label }}
  </span>
</template>
