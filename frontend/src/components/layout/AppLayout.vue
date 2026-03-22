<script setup lang="ts">
import Sidebar from './Sidebar.vue'
import HeaderBar from './Header.vue'
</script>

<template>
  <div class="min-h-screen bg-surface">
    <Sidebar />
    <div class="ml-64 flex flex-col min-h-screen">
      <HeaderBar />
      <main class="flex-1 p-8 overflow-y-auto">
        <RouterView />
      </main>
    </div>
  </div>
</template>
