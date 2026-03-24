<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import type { FormInstance, FormRules } from 'element-plus'
import { ElMessage } from 'element-plus'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()
const formRef = ref<FormInstance>()

const isDemo = import.meta.env.VITE_DEMO === 'true'

const form = reactive({
  email: '',
  password: '',
})

const rules: FormRules = {
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入有效邮箱', trigger: 'blur' },
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码至少6位', trigger: 'blur' },
  ],
}

const demoAccounts = [
  { label: 'Jamie (Admin)', email: 'admin@kol-crm.com', desc: 'Full access, all regions, crawler & admin', icon: 'shield_person' },
  { label: 'Kevin (Manager)', email: 'manager@kol-crm.com', desc: 'Regional KOLs, create/edit/delete/export', icon: 'supervisor_account' },
  { label: 'Ethan (BD)', email: 'bd@kol-crm.com', desc: 'Regional KOLs, create/edit/follow-up', icon: 'person' },
  { label: 'Sophia (BD PT)', email: 'part@kol-crm.com', desc: 'View-only, follow-up own KOLs', icon: 'person_outline' },
]

const loading = ref(false)

async function doLogin(email: string, password: string) {
  loading.value = true
  try {
    await authStore.login({ email, password })
    ElMessage.success('登录成功')
    const redirect = (route.query.redirect as string) || '/dashboard'
    router.push(redirect)
  } catch (err: any) {
    ElMessage.error(err.response?.data?.detail || '登录失败，请检查账号密码')
  } finally {
    loading.value = false
  }
}

async function handleLogin() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  await doLogin(form.email, form.password)
}

async function demoLogin(email: string) {
  await doLogin(email, 'demo123')
}
</script>

<template>
  <div class="min-h-screen flex items-center justify-center bg-gradient-to-br from-[#4d41df] via-[#5f49c6] to-[#675df9] font-body relative overflow-hidden">
    <!-- Decorative blurs -->
    <div class="absolute top-[-20%] left-[-10%] w-[600px] h-[600px] rounded-full bg-white/5 blur-3xl"></div>
    <div class="absolute bottom-[-20%] right-[-10%] w-[500px] h-[500px] rounded-full bg-white/5 blur-3xl"></div>

    <div class="relative z-10 w-full max-w-md mx-4 px-1">
      <!-- Logo -->
      <div class="text-center mb-8">
        <div class="inline-flex items-center justify-center w-14 h-14 rounded-2xl bg-white/20 backdrop-blur-sm mb-4">
          <span class="material-symbols-outlined text-white text-3xl">hub</span>
        </div>
        <h1 class="font-headline text-3xl font-extrabold text-white tracking-tight">KOL CRM</h1>
        <p class="text-white/60 text-sm mt-1">达人管理系统</p>
      </div>

      <!-- Card -->
      <div class="bg-white rounded-2xl shadow-2xl shadow-black/20 p-5 md:p-8">
        <!-- Demo mode: role quick-login -->
        <template v-if="isDemo">
          <p class="text-sm text-on-surface-variant mb-4 font-medium">选择角色登录，体验不同权限：</p>
          <div class="space-y-3">
            <button
              v-for="acc in demoAccounts"
              :key="acc.email"
              @click="demoLogin(acc.email)"
              :disabled="loading"
              class="w-full flex items-center gap-3 md:gap-4 p-3 md:p-4 rounded-xl bg-surface-low hover:bg-primary-fixed/40 transition group cursor-pointer text-left disabled:opacity-50 min-h-[56px]"
            >
              <div class="w-10 h-10 rounded-xl bg-primary-fixed flex items-center justify-center shrink-0 group-hover:bg-primary group-hover:text-white transition">
                <span class="material-symbols-outlined text-xl text-primary group-hover:text-white transition">{{ acc.icon }}</span>
              </div>
              <div class="flex-1 min-w-0">
                <div class="text-sm font-semibold text-on-surface">{{ acc.label }}</div>
                <div class="text-xs text-outline mt-0.5 truncate">{{ acc.desc }}</div>
              </div>
              <span class="material-symbols-outlined text-lg text-outline-variant group-hover:text-primary transition">arrow_forward</span>
            </button>
          </div>
        </template>

        <!-- Normal login form -->
        <template v-else>
          <h2 class="font-headline text-xl font-bold text-on-surface mb-6">登录你的账号</h2>
          <el-form ref="formRef" :model="form" :rules="rules" label-position="top" size="large">
            <el-form-item label="邮箱" prop="email">
              <el-input
                v-model="form.email"
                placeholder="请输入邮箱"
                prefix-icon="Message"
                @keyup.enter="handleLogin"
              />
            </el-form-item>
            <el-form-item label="密码" prop="password">
              <el-input
                v-model="form.password"
                type="password"
                placeholder="请输入密码"
                prefix-icon="Lock"
                show-password
                @keyup.enter="handleLogin"
              />
            </el-form-item>
            <el-form-item>
              <button
                :disabled="loading"
                @click.prevent="handleLogin"
                class="w-full py-3 rounded-xl bg-gradient-to-r from-primary to-primary-container text-white font-semibold text-sm shadow-lg shadow-primary/20 hover:shadow-xl hover:shadow-primary/30 transition disabled:opacity-50 cursor-pointer"
              >
                {{ loading ? '登录中...' : '登录' }}
              </button>
            </el-form-item>
          </el-form>
        </template>
      </div>
    </div>
  </div>
</template>
