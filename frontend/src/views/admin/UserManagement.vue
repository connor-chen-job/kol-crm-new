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
const dialogVisible = ref(false)
const isEditing = ref(false)
const editingId = ref<string | null>(null)
const submitting = ref(false)

const form = reactive({
  email: '',
  full_name: '',
  password: '',
  role: UserRole.BD_FULLTIME as UserRole,
  is_active: true,
  permissions: [] as string[],
})

// Permission definitions
const allPermissions = [
  { key: 'view_all_kols', label: 'View all KOLs', labelZh: '查看所有 KOL' },
  { key: 'view_region_kols', label: 'View region KOLs', labelZh: '查看本区域 KOL' },
  { key: 'create_kol', label: 'Create KOL', labelZh: '新建 KOL' },
  { key: 'edit_kol', label: 'Edit KOL', labelZh: '编辑 KOL' },
  { key: 'delete_kol', label: 'Delete KOL', labelZh: '删除 KOL' },
  { key: 'export_kol', label: 'Export KOL', labelZh: '导出 KOL' },
  { key: 'manage_campaigns', label: 'Manage campaigns', labelZh: '管理活动记录' },
  { key: 'followup_all', label: 'Follow-up all KOLs', labelZh: '跟进所有 KOL' },
  { key: 'followup_own', label: 'Follow-up own KOLs', labelZh: '跟进自己的 KOL' },
  { key: 'view_crawler', label: 'View crawler', labelZh: '查看爬虫' },
  { key: 'manage_crawler', label: 'Manage crawler', labelZh: '管理爬虫任务' },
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
  [UserRole.BD_FULLTIME]: ['view_region_kols', 'create_kol', 'edit_kol', 'manage_campaigns', 'followup_own'],
  [UserRole.BD_PARTTIME]: ['view_region_kols', 'followup_own'],
}

const roleOptions = [
  { label: 'Admin', value: UserRole.ADMIN },
  { label: 'Regional Manager', value: UserRole.REGIONAL_MANAGER },
  { label: 'BD Full-time', value: UserRole.BD_FULLTIME },
  { label: 'BD Part-time', value: UserRole.BD_PARTTIME },
]

const roleColors: Record<string, string> = {
  [UserRole.ADMIN]: 'bg-red-100 text-red-700',
  [UserRole.REGIONAL_MANAGER]: 'bg-amber-100 text-amber-700',
  [UserRole.BD_FULLTIME]: 'bg-blue-100 text-blue-700',
  [UserRole.BD_PARTTIME]: 'bg-slate-100 text-slate-600',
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
  form.role = UserRole.BD_FULLTIME
  form.is_active = true
  form.permissions = [...roleDefaults[UserRole.BD_FULLTIME]]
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
    const { data } = await client.get('/admin/users')
    users.value = data.items || data || []
  } catch {
    users.value = []
  } finally {
    loading.value = false
  }
}

async function handleSubmit() {
  if (!form.email || !form.full_name || (!isEditing.value && !form.password)) {
    ElMessage.warning('Please fill all required fields')
    return
  }
  submitting.value = true
  try {
    if (editingId.value) {
      await client.put(`/admin/users/${editingId.value}`, {
        full_name: form.full_name,
        role: form.role,
        is_active: form.is_active,
        ...(form.password ? { password: form.password } : {}),
      })
      ElMessage.success('User updated')
    } else {
      await client.post('/admin/users', {
        email: form.email,
        full_name: form.full_name,
        password: form.password,
        role: form.role,
      })
      ElMessage.success('User created')
    }
    dialogVisible.value = false
    await fetchUsers()
  } catch (err: any) {
    ElMessage.error(err.response?.data?.detail || 'Operation failed')
  } finally {
    submitting.value = false
  }
}

async function handleDelete(user: User) {
  await ElMessageBox.confirm(`Delete user ${user.full_name}?`, 'Confirm', { type: 'warning' })
  try {
    await client.delete(`/admin/users/${user.id}`)
    ElMessage.success('User deleted')
    await fetchUsers()
  } catch {
    ElMessage.error('Delete failed')
  }
}

async function toggleActive(user: User) {
  try {
    await client.put(`/admin/users/${user.id}`, { is_active: !user.is_active })
    ElMessage.success(user.is_active ? 'Disabled' : 'Enabled')
    await fetchUsers()
  } catch {
    ElMessage.error('Operation failed')
  }
}

onMounted(() => fetchUsers())
</script>

<template>
  <div v-loading="loading" class="font-body">
    <!-- Header -->
    <div class="flex items-end justify-between mb-6">
      <div>
        <h1 class="font-headline text-3xl font-extrabold text-on-surface tracking-tight">
          {{ locale === 'zh' ? '用户管理' : 'User Management' }}
        </h1>
        <p class="mt-1 text-sm text-on-surface-variant">
          {{ locale === 'zh' ? '管理用户账号和角色权限' : 'Manage user accounts and role permissions' }}
        </p>
      </div>
      <button
        class="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-gradient-to-r from-primary to-primary-container text-white text-sm font-semibold shadow-lg shadow-primary/20 transition cursor-pointer"
        @click="openCreateDialog"
      >
        <span class="material-symbols-outlined text-lg">person_add</span>
        {{ locale === 'zh' ? '新建用户' : 'Add User' }}
      </button>
    </div>

    <!-- User list -->
    <div class="bg-surface-card rounded-xl shadow-[0_20px_40px_rgba(77,65,223,0.04)] overflow-hidden">
      <table class="w-full">
        <thead>
          <tr class="text-left">
            <th class="px-6 py-4 text-[10px] font-semibold uppercase tracking-wider text-outline">
              {{ locale === 'zh' ? '用户' : 'User' }}
            </th>
            <th class="px-4 py-4 text-[10px] font-semibold uppercase tracking-wider text-outline">
              {{ locale === 'zh' ? '角色' : 'Role' }}
            </th>
            <th class="px-4 py-4 text-[10px] font-semibold uppercase tracking-wider text-outline">
              {{ locale === 'zh' ? '权限' : 'Permissions' }}
            </th>
            <th class="px-4 py-4 text-[10px] font-semibold uppercase tracking-wider text-outline">
              {{ locale === 'zh' ? '状态' : 'Status' }}
            </th>
            <th class="px-4 py-4 text-[10px] font-semibold uppercase tracking-wider text-outline">
              {{ locale === 'zh' ? '操作' : 'Actions' }}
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
                {{ (roleDefaults[user.role] || []).length }} permissions
              </span>
            </td>
            <td class="px-4 py-4">
              <div class="flex items-center gap-1.5">
                <span :class="['w-2 h-2 rounded-full', user.is_active ? 'bg-emerald-500' : 'bg-slate-300']"></span>
                <span class="text-xs font-medium" :class="user.is_active ? 'text-emerald-600' : 'text-slate-400'">
                  {{ user.is_active ? 'Active' : 'Disabled' }}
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
    </div>

    <!-- Create/Edit Dialog -->
    <el-dialog v-model="dialogVisible" :title="isEditing ? 'Edit User' : 'New User'" width="600px" destroy-on-close>
      <div class="space-y-5 font-body">
        <!-- Basic info -->
        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="text-xs text-outline uppercase tracking-wider font-medium mb-1.5 block">Email</label>
            <input
              v-model="form.email"
              :disabled="isEditing"
              type="email"
              placeholder="user@company.com"
              class="w-full px-3 py-2.5 rounded-lg bg-surface-low text-sm text-on-surface border-none focus:outline-none focus:ring-2 focus:ring-primary/20 disabled:opacity-50"
            />
          </div>
          <div>
            <label class="text-xs text-outline uppercase tracking-wider font-medium mb-1.5 block">Name</label>
            <input
              v-model="form.full_name"
              type="text"
              placeholder="Full name"
              class="w-full px-3 py-2.5 rounded-lg bg-surface-low text-sm text-on-surface border-none focus:outline-none focus:ring-2 focus:ring-primary/20"
            />
          </div>
        </div>

        <div>
          <label class="text-xs text-outline uppercase tracking-wider font-medium mb-1.5 block">
            Password {{ isEditing ? '(leave blank to keep)' : '' }}
          </label>
          <input
            v-model="form.password"
            type="password"
            :placeholder="isEditing ? '••••••••' : 'Min 6 characters'"
            class="w-full px-3 py-2.5 rounded-lg bg-surface-low text-sm text-on-surface border-none focus:outline-none focus:ring-2 focus:ring-primary/20"
          />
        </div>

        <!-- Role selector -->
        <div>
          <label class="text-xs text-outline uppercase tracking-wider font-medium mb-2 block">Role</label>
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

        <!-- Permissions checkboxes -->
        <div>
          <div class="flex items-center justify-between mb-2">
            <label class="text-xs text-outline uppercase tracking-wider font-medium">Permissions</label>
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
          <label class="text-xs text-outline uppercase tracking-wider font-medium">Status</label>
          <button
            :class="[
              'px-4 py-1.5 rounded-full text-xs font-medium transition cursor-pointer',
              form.is_active ? 'bg-emerald-100 text-emerald-700' : 'bg-red-100 text-red-700',
            ]"
            @click="form.is_active = !form.is_active"
          >
            {{ form.is_active ? 'Active' : 'Disabled' }}
          </button>
        </div>
      </div>

      <template #footer>
        <div class="flex justify-end gap-3">
          <button
            class="px-5 py-2 rounded-lg bg-surface-low text-sm text-on-surface-variant font-medium hover:bg-surface-high transition cursor-pointer"
            @click="dialogVisible = false"
          >
            Cancel
          </button>
          <button
            :disabled="submitting"
            class="px-5 py-2 rounded-lg bg-primary text-white text-sm font-semibold hover:bg-primary-container transition cursor-pointer disabled:opacity-50"
            @click="handleSubmit"
          >
            {{ submitting ? 'Saving...' : 'Save' }}
          </button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>
