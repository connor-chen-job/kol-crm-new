<script setup lang="ts">
import { ref } from 'vue'
import Sidebar from './Sidebar.vue'
import HeaderBar from './Header.vue'

const collapse = ref(false)

function toggleCollapse() {
  collapse.value = !collapse.value
}
</script>

<template>
  <el-container class="app-layout">
    <Sidebar :collapse="collapse" />
    <el-container direction="vertical">
      <HeaderBar :collapse="collapse" @toggle-collapse="toggleCollapse" />
      <el-main class="main-content">
        <RouterView />
      </el-main>
    </el-container>
  </el-container>
</template>

<style scoped lang="scss">
.app-layout {
  height: 100vh;
  overflow: hidden;

  .main-content {
    background: #f0f2f5;
    overflow-y: auto;
    padding: 20px;
  }
}
</style>
