<script setup lang="ts">
import { computed } from 'vue'
import { CollaborationStatus } from '@/types/collaboration'

const props = defineProps<{
  status: string
}>()

const statusMap: Record<string, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  [CollaborationStatus.IDENTIFIED]: { label: '已识别', type: 'info' },
  [CollaborationStatus.CONTACTED]: { label: '已联系', type: 'primary' },
  [CollaborationStatus.NEGOTIATING]: { label: '谈判中', type: 'warning' },
  [CollaborationStatus.AGREED]: { label: '已达成', type: 'primary' },
  [CollaborationStatus.CONTENT_REVIEW]: { label: '内容审核', type: 'warning' },
  [CollaborationStatus.PUBLISHED]: { label: '已发布', type: 'success' },
  [CollaborationStatus.PAID]: { label: '已付款', type: 'success' },
  [CollaborationStatus.CANCELLED]: { label: '已取消', type: 'danger' },
  // Campaign statuses
  draft: { label: '草稿', type: 'info' },
  active: { label: '进行中', type: 'success' },
  paused: { label: '已暂停', type: 'warning' },
  completed: { label: '已完成', type: 'primary' },
  cancelled: { label: '已取消', type: 'danger' },
}

const config = computed(() => statusMap[props.status] || { label: props.status, type: 'info' as const })
</script>

<template>
  <el-tag :type="config.type" effect="light" size="small">
    {{ config.label }}
  </el-tag>
</template>
