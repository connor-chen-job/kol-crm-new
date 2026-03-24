<script setup lang="ts">
import { computed } from 'vue'
import { useAuthStore } from '@/stores/auth'
import Sidebar from './Sidebar.vue'
import HeaderBar from './Header.vue'

const authStore = useAuthStore()
// Key changes when user switches role, forcing full re-render of child views
const layoutKey = computed(() => `${authStore.user?.id}-${authStore.user?.role}`)
</script>

<template>
  <div class="min-h-screen bg-surface">
    <Sidebar :key="layoutKey" />
    <div class="ml-64 flex flex-col min-h-screen">
      <HeaderBar />
      <main class="flex-1 p-8 overflow-y-auto">
        <RouterView :key="layoutKey" />
      </main>
    </div>
  </div>
</template>
