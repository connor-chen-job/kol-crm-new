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

/**
 * Validate redirect target to prevent open redirect attacks.
 * Only allows paths that match a known route in the router, with no query/hash.
 */
function validateRedirect(target: string): string {
  const fallback = '/dashboard'
  if (!target || typeof target !== 'string') return fallback
  // Must start with exactly one slash, no protocol, no double-slash
  if (!target.startsWith('/') || target.startsWith('//') || target.includes('://')) return fallback
  // Strip any query string or hash — only keep the pathname
  const pathname = target.split('?')[0].split('#')[0]
  if (!pathname || pathname === '/login') return fallback
  // Resolve against the router — reject if no route matches
  const resolved = router.resolve(pathname)
  if (!resolved.matched.length) return fallback
  return pathname
}

async function doLogin(email: string, password: string) {
  loading.value = true
  try {
    await authStore.login({ email, password })
    ElMessage.success('登录成功')
    const redirect = (route.query.redirect as string) || '/dashboard'
    // Prevent open redirect — whitelist against known routes only
    const safeRedirect = validateRedirect(redirect)
    router.push(safeRedirect)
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
          <h2 class="font-headline text-xl font-bold text-on-surface mb-6">Sign in</h2>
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
      </div>
    </div>
  </div>
</template>
