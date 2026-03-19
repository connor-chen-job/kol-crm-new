<script setup lang="ts">
import { reactive } from 'vue'
import type { KOLFilter } from '@/types/kol'

const emit = defineEmits<{
  (e: 'filter-change', filters: KOLFilter): void
  (e: 'reset'): void
}>()

const filters = reactive<KOLFilter>({
  keyword: '',
  region: '',
  source: '',
  followers_min: undefined,
  followers_max: undefined,
  engagement_min: undefined,
  engagement_max: undefined,
  score_min: undefined,
  score_max: undefined,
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

const sourceOptions = [
  { label: '全部', value: '' },
  { label: '手动录入', value: 'manual' },
  { label: '爬虫抓取', value: 'crawler' },
  { label: '批量导入', value: 'import' },
  { label: 'API同步', value: 'api' },
]

function handleSearch() {
  const cleaned: KOLFilter = {}
  if (filters.keyword) cleaned.keyword = filters.keyword
  if (filters.region) cleaned.region = filters.region
  if (filters.source) cleaned.source = filters.source
  if (filters.followers_min !== undefined) cleaned.followers_min = filters.followers_min
  if (filters.followers_max !== undefined) cleaned.followers_max = filters.followers_max
  if (filters.engagement_min !== undefined) cleaned.engagement_min = filters.engagement_min
  if (filters.engagement_max !== undefined) cleaned.engagement_max = filters.engagement_max
  if (filters.score_min !== undefined) cleaned.score_min = filters.score_min
  if (filters.score_max !== undefined) cleaned.score_max = filters.score_max
  if (filters.tags && filters.tags.length > 0) cleaned.tags = filters.tags
  emit('filter-change', cleaned)
}

function handleReset() {
  filters.keyword = ''
  filters.region = ''
  filters.source = ''
  filters.followers_min = undefined
  filters.followers_max = undefined
  filters.engagement_min = undefined
  filters.engagement_max = undefined
  filters.score_min = undefined
  filters.score_max = undefined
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
        <el-select v-model="filters.region" placeholder="选择地区" clearable style="width: 130px">
          <el-option v-for="opt in regionOptions" :key="opt.value" :label="opt.label" :value="opt.value" />
        </el-select>
      </el-form-item>
      <el-form-item label="来源">
        <el-select v-model="filters.source" placeholder="选择来源" clearable style="width: 130px">
          <el-option v-for="opt in sourceOptions" :key="opt.value" :label="opt.label" :value="opt.value" />
        </el-select>
      </el-form-item>
      <el-form-item label="粉丝数">
        <el-input-number v-model="filters.followers_min" :min="0" placeholder="最小" controls-position="right" style="width: 120px" />
        <span style="margin: 0 4px">-</span>
        <el-input-number v-model="filters.followers_max" :min="0" placeholder="最大" controls-position="right" style="width: 120px" />
      </el-form-item>
      <el-form-item label="互动率">
        <el-input-number v-model="filters.engagement_min" :min="0" :max="100" :step="0.1" placeholder="最小%" controls-position="right" style="width: 110px" />
        <span style="margin: 0 4px">-</span>
        <el-input-number v-model="filters.engagement_max" :min="0" :max="100" :step="0.1" placeholder="最大%" controls-position="right" style="width: 110px" />
      </el-form-item>
      <el-form-item label="质量分">
        <el-input-number v-model="filters.score_min" :min="0" :max="100" placeholder="最小" controls-position="right" style="width: 100px" />
        <span style="margin: 0 4px">-</span>
        <el-input-number v-model="filters.score_max" :min="0" :max="100" placeholder="最大" controls-position="right" style="width: 100px" />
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
