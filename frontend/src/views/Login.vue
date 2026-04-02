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
    { required: true, message: 'Please enter your email', trigger: 'blur' },
    { type: 'email', message: 'Please enter a valid email', trigger: 'blur' },
  ],
  password: [
    { required: true, message: 'Please enter your password', trigger: 'blur' },
    { min: 6, message: 'Password must be at least 6 characters', trigger: 'blur' },
  ],
}

const demoAccounts = [
  {
    label: 'Jamie (Admin)',
    email: 'admin@kol-crm.com',
    desc: 'Full access, all regions, crawler & admin',
    icon: 'shield_person',
  },
  {
    label: 'Kevin (Manager)',
    email: 'manager@kol-crm.com',
    desc: 'Regional KOLs, create/edit/delete/export',
    icon: 'supervisor_account',
  },
  { label: 'Ethan (BD)', email: 'bd@kol-crm.com', desc: 'Regional KOLs, create/edit/follow-up', icon: 'person' },
  { label: 'Sophia (BD PT)', email: 'part@kol-crm.com', desc: 'View-only, follow-up own KOLs', icon: 'person_outline' },
]

const loading = ref(false)

async function doLogin(email: string, password: string) {
  loading.value = true
  try {
    await authStore.login({ email, password })
    ElMessage.success('Login successful')
    const redirect = (route.query.redirect as string) || '/dashboard'
    router.push(redirect)
  } catch (err: any) {
    ElMessage.error(err.response?.data?.detail || 'Login failed, please check your credentials')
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
  <div class="min-h-screen flex font-body relative overflow-hidden">
    <!-- Left: Editorial branding -->
    <div
      class="hidden lg:flex lg:w-1/2 bg-gradient-to-br from-primary via-primary-container to-secondary relative items-center justify-center"
    >
      <div class="absolute inset-0 bg-black/20"></div>
      <!-- Decorative blurs -->
      <div class="absolute top-[-20%] left-[-10%] w-[600px] h-[600px] rounded-full bg-white/5 blur-3xl"></div>
      <div class="absolute bottom-[-20%] right-[-10%] w-[500px] h-[500px] rounded-full bg-white/5 blur-3xl"></div>
      <div class="relative z-10 px-16 max-w-lg">
        <div class="inline-flex items-center justify-center w-14 h-14 rounded-2xl bg-white/20 backdrop-blur-sm mb-8">
          <span class="material-symbols-outlined text-white text-3xl">local_cafe</span>
        </div>
        <h1 class="font-headline text-5xl font-extrabold text-white tracking-tight leading-tight">
          The <span class="text-primary-fixed">BGW</span> Workspace
        </h1>
        <p class="text-white/60 text-lg mt-4 leading-relaxed">
          Manage your key opinion leaders, campaigns, and collaborations in one unified admin workspace.
        </p>
      </div>
    </div>

    <!-- Right: Login form -->
    <div class="flex-1 flex items-center justify-center bg-surface px-4">
      <div class="w-full max-w-md mx-4 px-1">
        <!-- Mobile logo (hidden on desktop where left panel shows) -->
        <div class="text-center mb-8 lg:hidden">
          <div
            class="inline-flex items-center justify-center w-14 h-14 rounded-2xl bg-gradient-to-br from-primary to-primary-container mb-4"
          >
            <span class="material-symbols-outlined text-white text-3xl">local_cafe</span>
          </div>
          <h1 class="font-headline text-3xl font-extrabold text-on-surface tracking-tight">BGW Cafe Bar</h1>
          <p class="text-on-surface-variant text-sm mt-1">Admin Workspace</p>
        </div>

        <!-- Card -->
        <div class="bg-white rounded-2xl shadow-2xl shadow-black/10 p-5 md:p-8">
          <h2 class="font-headline text-xl font-bold text-on-surface mb-1">Welcome back</h2>
          <p class="text-sm text-on-surface-variant mb-6">Sign in to your workspace</p>
          <el-form ref="formRef" :model="form" :rules="rules" label-position="top" size="large">
            <el-form-item label="Email" prop="email">
              <el-input v-model="form.email" placeholder="Enter your email" @keyup.enter="handleLogin">
                <template #prefix>
                  <span class="material-symbols-outlined text-outline text-lg">mail</span>
                </template>
              </el-input>
            </el-form-item>
            <el-form-item label="Password" prop="password">
              <el-input
                v-model="form.password"
                type="password"
                placeholder="Enter your password"
                show-password
                @keyup.enter="handleLogin"
              >
                <template #prefix>
                  <span class="material-symbols-outlined text-outline text-lg">lock</span>
                </template>
              </el-input>
            </el-form-item>
            <el-form-item>
              <button
                :disabled="loading"
                class="w-full py-3 rounded-xl bg-gradient-to-r from-primary to-primary-container text-white font-semibold text-sm shadow-lg shadow-primary/20 hover:shadow-xl hover:shadow-primary/30 transition disabled:opacity-50 cursor-pointer"
                @click.prevent="handleLogin"
              >
                {{ loading ? 'Signing in...' : 'Sign In' }}
              </button>
            </el-form-item>
          </el-form>
        </div>
      </div>
    </div>
  </div>
</template>
