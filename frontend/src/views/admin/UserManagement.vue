<script setup lang="ts">
import { ref, reactive, computed, onMounted, watch } from 'vue'
import client from '@/api/client'
import type { User, UserCreatePayload, UserUpdatePayload } from '@/types/user'
import { UserRole } from '@/types/user'
import { useI18n } from '@/i18n'
import { ElMessage, ElMessageBox } from 'element-plus'

const { t, locale } = useI18n()
const loading = ref(false)
const users = ref<User[]>([])
const total = ref(0)
const page = ref(1)
const pageSize = 20
const dialogVisible = ref(false)
const isEditing = ref(false)
const editingId = ref<string | null>(null)
const submitting = ref(false)

const form = reactive({
  email: '',
  full_name: '',
  password: '',
  role: UserRole.PAYFI_BD as UserRole,
  is_active: true,
  permissions: [] as string[],
  region_id: '',
  can_view_all_kols: false,
})

const regionOptions = ref<{ label: string; value: string }[]>([])

async function loadRegions() {
  try {
    const { data } = await client.get('/regions')
    const items = data.items || data || []
    regionOptions.value = items.map((r: any) => ({
      label: r.code + ' - ' + r.name,
      value: r.id,
    }))
  } catch {
    regionOptions.value = []
  }
}

// Permission definitions
const allPermissions = [
  { key: 'view_all_kols', label: 'View all KOLs', labelZh: '查看所有 KOL' },
  { key: 'view_region_kols', label: 'View region KOLs', labelZh: '查看区域 KOL' },
  { key: 'create_kol', label: 'Create KOL', labelZh: '创建 KOL' },
  { key: 'edit_kol', label: 'Edit KOL', labelZh: '编辑 KOL' },
  { key: 'delete_kol', label: 'Delete KOL', labelZh: '删除 KOL' },
  { key: 'export_kol', label: 'Export KOL', labelZh: '导出 KOL' },
  { key: 'manage_campaigns', label: 'Manage campaigns', labelZh: '管理推广' },
  { key: 'followup_all', label: 'Follow-up all KOLs', labelZh: '跟进所有 KOL' },
  { key: 'followup_own', label: 'Follow-up own KOLs', labelZh: '跟进自己的 KOL' },
  { key: 'view_crawler', label: 'View crawler', labelZh: '查看爬虫' },
  { key: 'manage_crawler', label: 'Manage crawler', labelZh: '管理爬虫' },
  { key: 'manage_users', label: 'Manage users', labelZh: '管理用户' },
  { key: 'region_filter', label: 'Region filter', labelZh: '区域筛选' },
]

// Default permissions per role
const roleDefaults: Record<string, string[]> = {
  [UserRole.ADMIN]: allPermissions.map((p) => p.key),
  [UserRole.REGIONAL_MANAGER]: [
    'view_region_kols',
    'create_kol',
    'edit_kol',
    'delete_kol',
    'export_kol',
    'manage_campaigns',
    'followup_all',
    'followup_own',
  ],
  [UserRole.PAYFI_BD]: ['view_region_kols', 'create_kol', 'edit_kol', 'manage_campaigns', 'followup_own'],
  [UserRole.TRADING_BD]: ['view_region_kols', 'followup_own'],
}

const roleOptions = computed(() => [
  { label: t('role.admin'), value: UserRole.ADMIN },
  { label: t('role.regional_manager'), value: UserRole.REGIONAL_MANAGER },
  { label: t('role.payfi_bd'), value: UserRole.PAYFI_BD },
  { label: t('role.trading_bd'), value: UserRole.TRADING_BD },
])

const roleColors: Record<string, string> = {
  [UserRole.ADMIN]: 'bg-red-100 text-red-700',
  [UserRole.REGIONAL_MANAGER]: 'bg-amber-100 text-amber-700',
  [UserRole.PAYFI_BD]: 'bg-blue-100 text-blue-700',
  [UserRole.TRADING_BD]: 'bg-slate-100 text-slate-600',
}

// When role changes, reset permissions to defaults
watch(
  () => form.role,
  (newRole) => {
    form.permissions = [...(roleDefaults[newRole] || [])]
  },
)

function openCreateDialog() {
  isEditing.value = false
  editingId.value = null
  form.email = ''
  form.full_name = ''
  form.password = ''
  form.role = UserRole.PAYFI_BD
  form.is_active = true
  form.permissions = [...roleDefaults[UserRole.PAYFI_BD]]
  form.region_id = ''
  form.can_view_all_kols = false
  dialogVisible.value = true
}

function openEditDialog(user: User) {
  isEditing.value = true
  editingId.value = user.id
  form.email = user.email
  form.full_name = user.full_name
  form.password = ''
  form.role = user.role
  form.is_active = user.is_active
  form.permissions = [...(roleDefaults[user.role] || [])]
  form.region_id = user.region_id || ''
  form.can_view_all_kols = user.can_view_all_kols || false
  dialogVisible.value = true
}

function togglePermission(key: string) {
  const idx = form.permissions.indexOf(key)
  if (idx >= 0) form.permissions.splice(idx, 1)
  else form.permissions.push(key)
}

async function fetchUsers() {
  loading.value = true
  try {
    const { data } = await client.get(`/admin/users?page=${page.value}&page_size=${pageSize}`)
    users.value = data.items || data || []
    total.value = data.total || users.value.length
  } catch {
    users.value = []
  } finally {
    loading.value = false
  }
}

const totalPages = computed(() => Math.ceil(total.value / pageSize) || 1)
const pageNumbers = computed(() => {
  const pages: number[] = []
  const start = Math.max(1, page.value - 2)
  const end = Math.min(totalPages.value, page.value + 2)
  for (let i = start; i <= end; i++) pages.push(i)
  return pages
})

function goPage(p: number) {
  if (p >= 1 && p <= totalPages.value) {
    page.value = p
    fetchUsers()
  }
}

async function handleSubmit() {
  if (!form.email || !form.full_name || (!isEditing.value && !form.password)) {
    ElMessage.warning(t('admin.fill_required'))
    return
  }
  // Client-side password validation (min 8, upper+lower+digit+special)
  const pw = form.password
  if (pw && (pw.length < 8 || !/[A-Z]/.test(pw) || !/[a-z]/.test(pw) || !/\d/.test(pw) || !/[!@#$%^&*()_+\-=\[\]{}|;:,.<>?]/.test(pw))) {
    ElMessage.warning(t('admin.password_rules'))
    return
  }
  // Region required for non-admin roles
  if (form.role !== UserRole.ADMIN && !form.region_id) {
    ElMessage.warning(t('admin.region_required'))
    return
  }
  submitting.value = true
  try {
    if (editingId.value) {
      const updatePayload: Record<string, any> = {
        email: form.email,
        full_name: form.full_name,
        role: form.role,
        is_active: form.is_active,
        region_id: form.region_id || null,
        can_view_all_kols: form.can_view_all_kols,
      }
      if (form.password) updatePayload.password = form.password
      await client.put(`/admin/users/${editingId.value}`, updatePayload)
      ElMessage.success(t('admin.user_updated'))
    } else {
      await client.post('/admin/users', {
        email: form.email,
        full_name: form.full_name,
        password: form.password,
        role: form.role,
        region_id: form.region_id || null,
        can_view_all_kols: form.can_view_all_kols,
      })
      ElMessage.success(t('admin.user_created'))
    }
    dialogVisible.value = false
    await fetchUsers()
  } catch (err: any) {
    ElMessage.error(err.response?.data?.detail || t('form.operation_failed'))
  } finally {
    submitting.value = false
  }
}

async function handleDelete(user: User) {
  await ElMessageBox.confirm(`Delete user ${user.full_name}?`, 'Confirm', { type: 'warning' })
  try {
    await client.delete(`/admin/users/${user.id}`)
    ElMessage.success(t('admin.user_deleted'))
    await fetchUsers()
  } catch {
    ElMessage.error(t('admin.delete_failed'))
  }
}

async function toggleActive(user: User) {
  try {
    await client.put(`/admin/users/${user.id}`, { is_active: !user.is_active })
    ElMessage.success(user.is_active ? t('admin.disabled') : t('admin.enabled'))
    await fetchUsers()
  } catch {
    ElMessage.error(t('form.operation_failed'))
  }
}

onMounted(() => {
  fetchUsers()
  loadRegions()
})
</script>

<template>
  <div class="font-body">
    <!-- Header -->
    <div class="flex items-end justify-between mb-6">
      <div>
        <h1 class="font-headline text-3xl font-extrabold text-on-surface tracking-tight">
          {{ t('admin.user_management') }}
        </h1>
        <p class="mt-1 text-sm text-on-surface-variant">{{ t('admin.user_subtitle') }}</p>
      </div>
      <button
        class="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-gradient-to-r from-primary to-primary-container text-white text-sm font-semibold shadow-lg shadow-primary/20 transition cursor-pointer"
        @click="openCreateDialog"
      >
        <span class="material-symbols-outlined text-lg">person_add</span>
        {{ t('admin.add_user') }}
      </button>
    </div>

    <!-- User list -->
    <div class="bg-surface-card rounded-xl shadow-[0_20px_40px_rgba(77,65,223,0.04)] overflow-hidden">
      <table class="w-full">
        <thead>
          <tr class="text-left">
            <th class="px-6 py-4 text-[10px] font-semibold uppercase tracking-wider text-outline">
              {{ t('admin.col_user') }}
            </th>
            <th class="px-4 py-4 text-[10px] font-semibold uppercase tracking-wider text-outline">
              {{ t('admin.col_role') }}
            </th>
            <th class="px-4 py-4 text-[10px] font-semibold uppercase tracking-wider text-outline">
              {{ t('admin.col_permissions') }}
            </th>
            <th class="px-4 py-4 text-[10px] font-semibold uppercase tracking-wider text-outline">
              {{ t('admin.col_status') }}
            </th>
            <th class="px-4 py-4 text-[10px] font-semibold uppercase tracking-wider text-outline">
              {{ t('admin.col_actions') }}
            </th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="user in users" :key="user.id" class="hover:bg-surface-low transition group">
            <td class="px-6 py-4">
              <div class="flex items-center gap-3">
                <div class="w-9 h-9 rounded-full bg-primary-fixed flex items-center justify-center">
                  <span class="text-primary font-bold text-sm">{{ user.full_name[0] }}</span>
                </div>
                <div>
                  <div class="text-sm font-semibold text-on-surface">{{ user.full_name }}</div>
                  <div class="text-xs text-outline">{{ user.email }}</div>
                </div>
              </div>
            </td>
            <td class="px-4 py-4">
              <span
                :class="[
                  'px-2.5 py-1 rounded-full text-xs font-medium',
                  roleColors[user.role] || 'bg-slate-100 text-slate-600',
                ]"
              >
                {{ roleOptions.find((r) => r.value === user.role)?.label || user.role }}
              </span>
            </td>
            <td class="px-4 py-4">
              <span class="text-xs text-on-surface-variant">
                {{ t('admin.permissions_count', { n: (roleDefaults[user.role] || []).length }) }}
              </span>
            </td>
            <td class="px-4 py-4">
              <div class="flex items-center gap-1.5">
                <span :class="['w-2 h-2 rounded-full', user.is_active ? 'bg-emerald-500' : 'bg-slate-300']"></span>
                <span class="text-xs font-medium" :class="user.is_active ? 'text-emerald-600' : 'text-slate-400'">
                  {{ user.is_active ? t('admin.active') : t('admin.disabled') }}
                </span>
              </div>
            </td>
            <td class="px-4 py-4">
              <div class="flex items-center gap-1 opacity-0 group-hover:opacity-100 transition">
                <button
                  class="p-1.5 rounded-lg hover:bg-surface-low transition cursor-pointer"
                  title="Edit"
                  @click="openEditDialog(user)"
                >
                  <span class="material-symbols-outlined text-lg text-on-surface-variant">edit</span>
                </button>
                <button
                  class="p-1.5 rounded-lg hover:bg-surface-low transition cursor-pointer"
                  :title="user.is_active ? 'Disable' : 'Enable'"
                  @click="toggleActive(user)"
                >
                  <span
                    class="material-symbols-outlined text-lg"
                    :class="user.is_active ? 'text-amber-500' : 'text-emerald-500'"
                  >
                    {{ user.is_active ? 'block' : 'check_circle' }}
                  </span>
                </button>
                <button
                  class="p-1.5 rounded-lg hover:bg-red-50 transition cursor-pointer"
                  title="Delete"
                  @click="handleDelete(user)"
                >
                  <span class="material-symbols-outlined text-lg text-error">delete</span>
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>

      <!-- Pagination -->
      <div
        v-if="total > pageSize"
        class="flex items-center justify-between px-6 py-4 border-t border-outline-variant/20"
      >
        <div class="text-xs text-outline">{{ total }} {{ t('admin.users_total') }}</div>
        <div class="flex items-center gap-1">
          <button
            :disabled="page <= 1"
            class="w-8 h-8 rounded-lg flex items-center justify-center text-sm hover:bg-surface-low disabled:opacity-30 transition cursor-pointer disabled:cursor-default"
            @click="goPage(page - 1)"
          >
            <span class="material-symbols-outlined text-lg">chevron_left</span>
          </button>
          <button
            v-for="p in pageNumbers"
            :key="p"
            :class="[
              'w-8 h-8 rounded-lg flex items-center justify-center text-sm font-medium transition cursor-pointer',
              p === page
                ? 'bg-primary text-white shadow-md shadow-primary/20'
                : 'text-on-surface-variant hover:bg-surface-low',
            ]"
            @click="goPage(p)"
          >
            {{ p }}
          </button>
          <button
            :disabled="page >= totalPages"
            class="w-8 h-8 rounded-lg flex items-center justify-center text-sm hover:bg-surface-low disabled:opacity-30 transition cursor-pointer disabled:cursor-default"
            @click="goPage(page + 1)"
          >
            <span class="material-symbols-outlined text-lg">chevron_right</span>
          </button>
        </div>
      </div>
    </div>

    <!-- Create/Edit Dialog -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEditing ? t('admin.edit_user') : t('admin.new_user')"
      width="600px"
      destroy-on-close
    >
      <div class="space-y-5 font-body">
        <!-- Basic info -->
        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="text-xs text-outline uppercase tracking-wider font-medium mb-1.5 block">{{
              t('admin.email')
            }}</label>
            <input
              v-model="form.email"
              type="email"
              placeholder="user@company.com"
              class="w-full px-3 py-2.5 rounded-lg bg-surface-low text-sm text-on-surface border-none focus:outline-none focus:ring-2 focus:ring-primary/20"
            />
          </div>
          <div>
            <label class="text-xs text-outline uppercase tracking-wider font-medium mb-1.5 block">{{
              t('admin.name')
            }}</label>
            <input
              v-model="form.full_name"
              type="text"
              :placeholder="t('admin.full_name_placeholder')"
              class="w-full px-3 py-2.5 rounded-lg bg-surface-low text-sm text-on-surface border-none focus:outline-none focus:ring-2 focus:ring-primary/20"
            />
          </div>
        </div>

        <div>
          <label class="text-xs text-outline uppercase tracking-wider font-medium mb-1.5 block">
            {{ t('admin.password') }} {{ isEditing ? t('admin.password_keep') : '' }}
          </label>
          <input
            v-model="form.password"
            type="password"
            :placeholder="isEditing ? '••••••••' : t('admin.password_placeholder')"
            class="w-full px-3 py-2.5 rounded-lg bg-surface-low text-sm text-on-surface border-none focus:outline-none focus:ring-2 focus:ring-primary/20"
          />
          <p class="text-[10px] text-outline mt-1">{{ t('admin.password_rules') }}</p>
        </div>

        <!-- Role selector -->
        <div>
          <label class="text-xs text-outline uppercase tracking-wider font-medium mb-2 block">{{
            t('admin.role')
          }}</label>
          <div class="grid grid-cols-4 gap-2">
            <button
              v-for="r in roleOptions"
              :key="r.value"
              :class="[
                'px-3 py-2.5 rounded-lg text-sm font-medium transition cursor-pointer text-center',
                form.role === r.value
                  ? 'bg-primary text-white shadow-md shadow-primary/20'
                  : 'bg-surface-low text-on-surface-variant hover:bg-surface-high',
              ]"
              @click="form.role = r.value"
            >
              {{ r.label }}
            </button>
          </div>
        </div>

        <!-- Region selector -->
        <div>
          <label class="text-xs text-outline uppercase tracking-wider font-medium mb-1.5 block">
            {{ t('admin.region') }}
            <span v-if="form.role !== UserRole.ADMIN" class="text-error">*</span>
          </label>
          <select
            v-model="form.region_id"
            class="w-full px-3 py-2.5 rounded-lg bg-surface-low text-sm text-on-surface border-none focus:outline-none focus:ring-2 focus:ring-primary/20"
          >
            <option value="">{{ t('admin.select_region') }}</option>
            <option v-for="r in regionOptions" :key="r.value" :value="r.value">
              {{ r.label }}
            </option>
          </select>
        </div>

        <!-- View All KOLs toggle -->
        <div class="flex items-center justify-between">
          <div>
            <label class="text-xs text-outline uppercase tracking-wider font-medium">{{
              t('admin.view_all_kols')
            }}</label>
            <p class="text-xs text-on-surface-variant mt-0.5">{{ t('admin.view_all_kols_hint') }}</p>
          </div>
          <button
            :class="[
              'px-4 py-1.5 rounded-full text-xs font-medium transition cursor-pointer',
              form.can_view_all_kols ? 'bg-primary-fixed/60 text-primary' : 'bg-surface-low text-on-surface-variant',
            ]"
            @click="form.can_view_all_kols = !form.can_view_all_kols"
          >
            {{ form.can_view_all_kols ? 'ON' : 'OFF' }}
          </button>
        </div>

        <!-- Permissions checkboxes -->
        <div>
          <div class="flex items-center justify-between mb-2">
            <label class="text-xs text-outline uppercase tracking-wider font-medium">{{
              t('admin.permissions')
            }}</label>
            <span class="text-xs text-outline">{{ form.permissions.length }}/{{ allPermissions.length }}</span>
          </div>
          <div class="grid grid-cols-2 gap-1.5">
            <button
              v-for="perm in allPermissions"
              :key="perm.key"
              :class="[
                'flex items-center gap-2 px-3 py-2 rounded-lg text-xs font-medium transition cursor-pointer text-left',
                form.permissions.includes(perm.key)
                  ? 'bg-primary-fixed/60 text-primary'
                  : 'bg-surface-low text-on-surface-variant hover:bg-surface-high',
              ]"
              @click="togglePermission(perm.key)"
            >
              <span class="material-symbols-outlined text-sm">
                {{ form.permissions.includes(perm.key) ? 'check_box' : 'check_box_outline_blank' }}
              </span>
              {{ locale === 'zh' ? perm.labelZh : perm.label }}
            </button>
          </div>
        </div>

        <!-- Active toggle (edit only) -->
        <div v-if="isEditing" class="flex items-center justify-between">
          <label class="text-xs text-outline uppercase tracking-wider font-medium">{{ t('admin.status') }}</label>
          <button
            :class="[
              'px-4 py-1.5 rounded-full text-xs font-medium transition cursor-pointer',
              form.is_active ? 'bg-emerald-100 text-emerald-700' : 'bg-red-100 text-red-700',
            ]"
            @click="form.is_active = !form.is_active"
          >
            {{ form.is_active ? t('admin.active') : t('admin.disabled') }}
          </button>
        </div>
      </div>

      <template #footer>
        <div class="flex justify-end gap-3">
          <button
            class="px-5 py-2 rounded-lg bg-surface-low text-sm text-on-surface-variant font-medium hover:bg-surface-high transition cursor-pointer"
            @click="dialogVisible = false"
          >
            {{ t('admin.cancel') }}
          </button>
          <button
            :disabled="submitting"
            class="px-5 py-2 rounded-lg bg-primary text-white text-sm font-semibold hover:bg-primary-container transition cursor-pointer disabled:opacity-50"
            @click="handleSubmit"
          >
            {{ submitting ? t('admin.saving') : t('admin.save') }}
          </button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>
