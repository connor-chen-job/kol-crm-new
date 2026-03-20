<script setup lang="ts">
import type { Component } from 'vue'

defineProps<{
  icon: Component
  label: string
  value: string | number
  trend?: number
  color?: string
}>()
</script>

<template>
  <el-card shadow="hover" class="metrics-card">
    <div class="metrics-card__content">
      <div class="metrics-card__info">
        <div class="metrics-card__label">{{ label }}</div>
        <div class="metrics-card__value">{{ value }}</div>
        <div v-if="trend !== undefined" class="metrics-card__trend" :class="{ up: trend > 0, down: trend < 0 }">
          <el-icon v-if="trend > 0"><arrow-up /></el-icon>
          <el-icon v-else-if="trend < 0"><arrow-down /></el-icon>
          <span>{{ Math.abs(trend) }}%</span>
        </div>
      </div>
      <div class="metrics-card__icon" :style="{ backgroundColor: color || '#409eff' }">
        <el-icon :size="28"><component :is="icon" /></el-icon>
      </div>
    </div>
  </el-card>
</template>

<style scoped lang="scss">
.metrics-card {
  &__content {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  &__label {
    font-size: 14px;
    color: #909399;
    margin-bottom: 8px;
  }

  &__value {
    font-size: 28px;
    font-weight: 600;
    color: #303133;
  }

  &__trend {
    display: flex;
    align-items: center;
    gap: 2px;
    font-size: 13px;
    margin-top: 4px;

    &.up {
      color: #67c23a;
    }

    &.down {
      color: #f56c6c;
    }
  }

  &__icon {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 56px;
    height: 56px;
    border-radius: 12px;
    color: #fff;
  }
}
</style>
