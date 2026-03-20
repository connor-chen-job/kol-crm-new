<script setup lang="ts">
import { reactive } from 'vue'
import type { KOLFilter } from '@/types/kol'

const emit = defineEmits<{
  (e: 'filter-change', filters: KOLFilter): void
  (e: 'reset'): void
}>()

const filters = reactive<KOLFilter>({
  keyword: '',
  region_id: '',
  min_followers: undefined,
  max_followers: undefined,
  min_engagement: undefined,
  max_engagement: undefined,
  min_score: undefined,
  max_score: undefined,
  tags: [],
})

const regionOptions = [
  { label: '全部', value: '' },
  { label: '中国', value: 'CN' },
  { label: '美国', value: 'US' },
  { label: '日本', value: 'JP' },
  { label: '韩国', value: 'KR' },
  { label: '东南亚', value: 'SEA' },
  { label: '欧洲', value: 'EU' },
  { label: '其他', value: 'OTHER' },
]

function handleSearch() {
  const cleaned: KOLFilter = {}
  if (filters.keyword) cleaned.keyword = filters.keyword
  if (filters.region_id) cleaned.region_id = filters.region_id
  if (filters.min_followers !== undefined) cleaned.min_followers = filters.min_followers
  if (filters.max_followers !== undefined) cleaned.max_followers = filters.max_followers
  if (filters.min_engagement !== undefined) cleaned.min_engagement = filters.min_engagement
  if (filters.max_engagement !== undefined) cleaned.max_engagement = filters.max_engagement
  if (filters.min_score !== undefined) cleaned.min_score = filters.min_score
  if (filters.max_score !== undefined) cleaned.max_score = filters.max_score
  if (filters.tags && filters.tags.length > 0) cleaned.tags = filters.tags
  emit('filter-change', cleaned)
}

function handleReset() {
  filters.keyword = ''
  filters.region_id = ''
  filters.min_followers = undefined
  filters.max_followers = undefined
  filters.min_engagement = undefined
  filters.max_engagement = undefined
  filters.min_score = undefined
  filters.max_score = undefined
  filters.tags = []
  emit('reset')
}
</script>

<template>
  <el-card shadow="never" class="filter-panel">
    <el-form :model="filters" inline label-width="auto">
      <el-form-item label="关键词">
        <el-input
          v-model="filters.keyword"
          placeholder="搜索名称/标签"
          clearable
          style="width: 180px"
          @keyup.enter="handleSearch"
        />
      </el-form-item>
      <el-form-item label="地区">
        <el-select v-model="filters.region_id" placeholder="选择地区" clearable style="width: 130px">
          <el-option v-for="opt in regionOptions" :key="opt.value" :label="opt.label" :value="opt.value" />
        </el-select>
      </el-form-item>
      <el-form-item label="粉丝数">
        <el-input-number v-model="filters.min_followers" :min="0" placeholder="最小" controls-position="right" style="width: 120px" />
        <span style="margin: 0 4px">-</span>
        <el-input-number v-model="filters.max_followers" :min="0" placeholder="最大" controls-position="right" style="width: 120px" />
      </el-form-item>
      <el-form-item label="互动率">
        <el-input-number v-model="filters.min_engagement" :min="0" :max="100" :step="0.1" placeholder="最小%" controls-position="right" style="width: 110px" />
        <span style="margin: 0 4px">-</span>
        <el-input-number v-model="filters.max_engagement" :min="0" :max="100" :step="0.1" placeholder="最大%" controls-position="right" style="width: 110px" />
      </el-form-item>
      <el-form-item label="质量分">
        <el-input-number v-model="filters.min_score" :min="0" :max="100" placeholder="最小" controls-position="right" style="width: 100px" />
        <span style="margin: 0 4px">-</span>
        <el-input-number v-model="filters.max_score" :min="0" :max="100" placeholder="最大" controls-position="right" style="width: 100px" />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="handleSearch">搜索</el-button>
        <el-button @click="handleReset">重置</el-button>
      </el-form-item>
    </el-form>
  </el-card>
</template>

<style scoped lang="scss">
.filter-panel {
  margin-bottom: 16px;

  :deep(.el-form-item) {
    margin-bottom: 12px;
  }
}
</style>
