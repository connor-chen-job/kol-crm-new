<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import {
  DataLine,
  User,
  Promotion,
  Connection,
  Link,
  Monitor,
  Setting,
} from '@element-plus/icons-vue'

defineProps<{
  collapse: boolean
}>()

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const activeMenu = computed(() => {
  const path = route.path
  if (path.startsWith('/kols')) return '/kols'
  if (path.startsWith('/campaigns')) return '/campaigns'
  if (path.startsWith('/collaborations')) return '/collaborations'
  if (path.startsWith('/affiliates')) return '/affiliates'
  if (path.startsWith('/crawler')) return '/crawler'
  if (path.startsWith('/admin')) return '/admin/users'
  return path
})

function handleSelect(index: string) {
  router.push(index)
}
</script>

<template>
  <el-aside :width="collapse ? '64px' : '220px'" class="sidebar">
    <div class="logo">
      <img src="/vite.svg" alt="Logo" class="logo-img" />
      <span v-show="!collapse" class="logo-text">KOL CRM</span>
    </div>
    <el-menu
      :default-active="activeMenu"
      :collapse="collapse"
      :collapse-transition="false"
      background-color="#001529"
      text-color="#ffffffb3"
      active-text-color="#409eff"
      @select="handleSelect"
    >
      <el-menu-item index="/dashboard">
        <el-icon><DataLine /></el-icon>
        <template #title>仪表盘</template>
      </el-menu-item>
      <el-menu-item index="/kols">
        <el-icon><User /></el-icon>
        <template #title>KOL池</template>
      </el-menu-item>
      <el-menu-item index="/campaigns">
        <el-icon><Promotion /></el-icon>
        <template #title>活动</template>
      </el-menu-item>
      <el-menu-item index="/collaborations">
        <el-icon><Connection /></el-icon>
        <template #title>合作</template>
      </el-menu-item>
      <el-menu-item index="/affiliates">
        <el-icon><Link /></el-icon>
        <template #title>Affiliate</template>
      </el-menu-item>
      <el-menu-item index="/crawler">
        <el-icon><Monitor /></el-icon>
        <template #title>爬虫</template>
      </el-menu-item>
      <el-menu-item v-if="authStore.isAdmin" index="/admin/users">
        <el-icon><Setting /></el-icon>
        <template #title>管理</template>
      </el-menu-item>
    </el-menu>
  </el-aside>
</template>

<style scoped lang="scss">
.sidebar {
  background-color: #001529;
  height: 100vh;
  overflow-y: auto;
  overflow-x: hidden;
  transition: width 0.3s;

  .logo {
    display: flex;
    align-items: center;
    justify-content: center;
    height: 60px;
    padding: 0 16px;
    gap: 8px;
    border-bottom: 1px solid #ffffff1a;

    .logo-img {
      width: 32px;
      height: 32px;
    }

    .logo-text {
      color: #fff;
      font-size: 18px;
      font-weight: 600;
      white-space: nowrap;
    }
  }

  :deep(.el-menu) {
    border-right: none;
  }
}
</style>
