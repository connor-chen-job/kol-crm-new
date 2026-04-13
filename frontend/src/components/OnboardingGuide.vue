<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { UserRole } from '@/types/user'
import { useI18n } from '@/i18n'

const router = useRouter()
const authStore = useAuthStore()
const { t } = useI18n()
const show = ref(false)
const step = ref(0)

const isAdmin = computed(() => authStore.user?.role === UserRole.ADMIN)
const isManager = computed(
  () => authStore.user?.role === UserRole.ADMIN || authStore.user?.role === UserRole.REGIONAL_MANAGER,
)

const steps = computed(() => {
  const base = [
    {
      icon: 'dashboard',
      titleKey: 'guide.step_dashboard_title',
      descKey: 'guide.step_dashboard_desc',
      action: '/dashboard',
    },
    {
      icon: 'group',
      titleKey: 'guide.step_kols_title',
      descKey: 'guide.step_kols_desc',
      action: '/kols',
    },
    {
      icon: 'upload_file',
      titleKey: 'guide.step_import_title',
      descKey: 'guide.step_import_desc',
      action: null,
    },
    {
      icon: 'edit',
      titleKey: 'guide.step_edit_title',
      descKey: 'guide.step_edit_desc',
      action: null,
    },
  ]
  if (isManager.value) {
    base.push({
      icon: 'public',
      titleKey: 'guide.step_region_title',
      descKey: 'guide.step_region_desc',
      action: '/region-board',
    })
  }
  if (isAdmin.value) {
    base.push({
      icon: 'settings',
      titleKey: 'guide.step_admin_title',
      descKey: 'guide.step_admin_desc',
      action: '/admin/users',
    })
  }
  base.push({
    icon: 'lock',
    titleKey: 'guide.step_security_title',
    descKey: 'guide.step_security_desc',
    action: null,
  })
  return base
})

const currentStep = computed(() => steps.value[step.value])
const isLast = computed(() => step.value >= steps.value.length - 1)

function next() {
  if (isLast.value) {
    close()
  } else {
    step.value++
  }
}

function prev() {
  if (step.value > 0) step.value--
}

function close() {
  show.value = false
  localStorage.setItem('onboarding_done', 'true')
}

function goTo() {
  if (currentStep.value.action) {
    close()
    router.push(currentStep.value.action)
  }
}

onMounted(() => {
  const done = localStorage.getItem('onboarding_done')
  if (!done) {
    show.value = true
  }
})
</script>

<template>
  <teleport to="body">
    <transition name="fade">
      <div
        v-if="show"
        class="fixed inset-0 z-[9999] flex items-center justify-center bg-black/50 backdrop-blur-sm"
        @click.self="close"
      >
        <div class="bg-white rounded-2xl shadow-2xl w-[480px] max-w-[90vw] overflow-hidden font-body">
          <!-- Progress bar -->
          <div class="h-1 bg-stone-100">
            <div
              class="h-full bg-primary transition-all duration-300"
              :style="{ width: ((step + 1) / steps.length) * 100 + '%' }"
            ></div>
          </div>

          <!-- Content -->
          <div class="p-8 text-center">
            <!-- Icon -->
            <div class="w-16 h-16 rounded-2xl bg-primary-fixed mx-auto flex items-center justify-center mb-5">
              <span class="material-symbols-outlined text-3xl text-primary">{{ currentStep.icon }}</span>
            </div>

            <!-- Step counter -->
            <div class="text-[10px] uppercase tracking-widest text-outline font-bold mb-2">
              {{ step + 1 }} / {{ steps.length }}
            </div>

            <!-- Title -->
            <h2 class="font-headline text-xl font-extrabold text-on-surface mb-3">
              {{ t(currentStep.titleKey) }}
            </h2>

            <!-- Description -->
            <p class="text-sm text-on-surface-variant leading-relaxed mb-6">
              {{ t(currentStep.descKey) }}
            </p>

            <!-- Action button -->
            <button
              v-if="currentStep.action"
              class="text-sm text-primary font-semibold hover:underline cursor-pointer mb-4"
              @click="goTo"
            >
              {{ t('guide.go_there') }} →
            </button>
          </div>

          <!-- Footer -->
          <div class="flex items-center justify-between px-8 py-4 bg-stone-50 border-t border-stone-100">
            <button
              class="text-sm text-outline hover:text-on-surface transition cursor-pointer"
              @click="close"
            >
              {{ t('guide.skip') }}
            </button>
            <div class="flex items-center gap-2">
              <button
                v-if="step > 0"
                class="px-4 py-2 rounded-lg bg-surface-low text-sm font-medium text-on-surface-variant hover:bg-surface-high transition cursor-pointer"
                @click="prev"
              >
                {{ t('guide.prev') }}
              </button>
              <button
                class="px-5 py-2 rounded-lg bg-primary text-white text-sm font-semibold hover:bg-primary-container transition cursor-pointer"
                @click="next"
              >
                {{ isLast ? t('guide.done') : t('guide.next') }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </transition>
  </teleport>
</template>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
