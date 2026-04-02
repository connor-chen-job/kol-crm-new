<script setup lang="ts">
import { computed } from 'vue'
import { CollaborationStatus } from '@/types/collaboration'

const props = defineProps<{
  status: string
}>()

const statusMap: Record<string, { label: string; colors: string }> = {
  [CollaborationStatus.YET_ASSIGNED_BD]: { label: 'Yet assigned BD', colors: 'bg-stone-100 text-stone-600' },
  [CollaborationStatus.ASSIGNED_BD]: { label: 'Assigned BD, but yet contacted', colors: 'bg-amber-100 text-amber-800' },
  [CollaborationStatus.CONTACTED]: { label: 'Contacted, but yet response', colors: 'bg-amber-100 text-amber-800' },
  [CollaborationStatus.RESPONDED]: { label: 'Responsed, negotiating', colors: 'bg-primary-fixed text-amber-900' },
  [CollaborationStatus.CONFIRMED]: {
    label: 'Confirmed, but yet whitelisted',
    colors: 'bg-secondary-fixed/30 text-secondary',
  },
  [CollaborationStatus.WHITELISTED]: { label: 'Confirmed, whitelisted', colors: 'bg-emerald-100 text-emerald-800' },
  [CollaborationStatus.REJECTED]: { label: 'Rejected', colors: 'bg-red-100 text-red-800' },
  // Campaign statuses
  draft: { label: 'Draft', colors: 'bg-stone-100 text-stone-600' },
  active: { label: 'Active', colors: 'bg-amber-100 text-amber-800' },
  paused: { label: 'Paused', colors: 'bg-secondary-fixed/30 text-secondary' },
  completed: { label: 'Completed', colors: 'bg-primary-fixed text-primary' },
}

const config = computed(() => statusMap[props.status] || { label: props.status, colors: 'bg-stone-100 text-stone-600' })
</script>

<template>
  <span :class="['inline-flex items-center px-2.5 py-1 rounded-full text-xs font-semibold', config.colors]">
    {{ config.label }}
  </span>
</template>
