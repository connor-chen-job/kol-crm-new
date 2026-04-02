<script setup lang="ts">
import { computed } from 'vue'
import { CollaborationStatus } from '@/types/collaboration'

const props = defineProps<{
  status: string
}>()

const statusMap: Record<string, { label: string; colors: string }> = {
  [CollaborationStatus.YET_ASSIGNED_BD]: { label: '未分配BD', colors: 'bg-stone-100 text-stone-600' },
  [CollaborationStatus.ASSIGNED_BD]: { label: '已分配BD', colors: 'bg-amber-100 text-amber-800' },
  [CollaborationStatus.CONTACTED]: { label: '已联系', colors: 'bg-amber-100 text-amber-800' },
  [CollaborationStatus.RESPONDED]: { label: '已回复', colors: 'bg-primary-fixed text-amber-900' },
  [CollaborationStatus.CONFIRMED]: { label: '已确认', colors: 'bg-secondary-fixed/30 text-secondary' },
  [CollaborationStatus.WHITELISTED]: { label: '已加白', colors: 'bg-emerald-100 text-emerald-800' },
  [CollaborationStatus.REJECTED]: { label: '已拒绝', colors: 'bg-red-100 text-red-800' },
  // Campaign statuses
  draft: { label: '草稿', colors: 'bg-stone-100 text-stone-600' },
  active: { label: '进行中', colors: 'bg-amber-100 text-amber-800' },
  paused: { label: '已暂停', colors: 'bg-secondary-fixed/30 text-secondary' },
  completed: { label: '已完成', colors: 'bg-primary-fixed text-primary' },
}

const config = computed(() => statusMap[props.status] || { label: props.status, colors: 'bg-stone-100 text-stone-600' })
</script>

<template>
  <span :class="['inline-flex items-center px-2.5 py-1 rounded-full text-xs font-semibold', config.colors]">
    {{ config.label }}
  </span>
</template>
