<script setup lang="ts">
import { reactive, ref, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import type { FormInstance, FormRules } from 'element-plus'
import { ElMessage } from 'element-plus'
import { useI18n } from '@/i18n'

const { t, locale } = useI18n()
const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()
const formRef = ref<FormInstance>()

const isDemo = import.meta.env.VITE_DEMO === 'true'

const form = reactive({
  email: '',
  password: '',
})

const rules = computed<FormRules>(() => ({
  email: [
    { required: true, message: t('login.email_required'), trigger: 'blur' },
    { type: 'email', message: t('login.email_invalid'), trigger: 'blur' },
  ],
  password: [
    { required: true, message: t('login.password_required'), trigger: 'blur' },
    { min: 6, message: t('login.password_min'), trigger: 'blur' },
  ],
}))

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
    ElMessage.success(t('login.login_success'))
    const redirect = (route.query.redirect as string) || '/dashboard'
    router.push(redirect)
  } catch (err: any) {
    ElMessage.error(err.response?.data?.detail || t('login.login_failed'))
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
          {{ t('login.bgw_workspace') }}
        </h1>
        <p class="text-white/60 text-lg mt-4 leading-relaxed">
          {{ t('login.workspace_desc') }}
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
          <h1 class="font-headline text-3xl font-extrabold text-on-surface tracking-tight">
            {{ t('sidebar.bgw_cafe') }}
          </h1>
          <p class="text-on-surface-variant text-sm mt-1">{{ t('sidebar.admin_workspace') }}</p>
        </div>

        <!-- Card -->
        <div class="bg-white rounded-2xl shadow-2xl shadow-black/10 p-5 md:p-8">
          <h2 class="font-headline text-xl font-bold text-on-surface mb-1">{{ t('login.welcome_back') }}</h2>
          <p class="text-sm text-on-surface-variant mb-6">{{ t('login.sign_in_workspace') }}</p>
          <el-form ref="formRef" :model="form" :rules="rules" label-position="top" size="large">
            <el-form-item :label="t('login.email_label')" prop="email">
              <el-input v-model="form.email" :placeholder="t('login.enter_email')" @keyup.enter="handleLogin">
                <template #prefix>
                  <span class="material-symbols-outlined text-outline text-lg">mail</span>
                </template>
              </el-input>
            </el-form-item>
            <el-form-item :label="t('login.password_label')" prop="password">
              <el-input
                v-model="form.password"
                type="password"
                :placeholder="t('login.enter_password')"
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
                {{ loading ? t('login.signing_in') : t('login.sign_in') }}
              </button>
            </el-form-item>
          </el-form>
        </div>
      </div>
    </div>
  </div>
</template>
