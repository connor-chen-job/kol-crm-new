<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import client from '@/api/client'
import type { User, UserCreatePayload, UserUpdatePayload } from '@/types/user'
import { UserRole } from '@/types/user'
import type { FormInstance, FormRules } from 'element-plus'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'

const loading = ref(false)
const users = ref<User[]>([])
const dialogVisible = ref(false)
const dialogTitle = ref('新建用户')
const editingId = ref<string | null>(null)
const formRef = ref<FormInstance>()
const submitting = ref(false)

const form = reactive({
  email: '',
  full_name: '',
  password: '',
  role: UserRole.BD_FULLTIME,
  is_active: true,
})

const rules: FormRules = {
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入有效邮箱', trigger: 'blur' },
  ],
  full_name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur', min: 6 }],
  role: [{ required: true, message: '请选择角色', trigger: 'change' }],
}

const roleOptions = [
  { label: '管理员', value: UserRole.ADMIN },
  { label: '区域经理', value: UserRole.REGIONAL_MANAGER },
  { label: 'BD全职', value: UserRole.BD_FULLTIME },
  { label: 'BD兼职', value: UserRole.BD_PARTTIME },
]

function roleLabel(role: string): string {
  const found = roleOptions.find((r) => r.value === role)
  return found ? found.label : role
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

function openCreateDialog() {
  dialogTitle.value = '新建用户'
  editingId.value = null
  form.email = ''
  form.full_name = ''
  form.password = ''
  form.role = UserRole.BD_FULLTIME
  form.is_active = true
  dialogVisible.value = true
}

function openEditDialog(user: User) {
  dialogTitle.value = '编辑用户'
  editingId.value = user.id
  form.email = user.email
  form.full_name = user.full_name
  form.password = ''
  form.role = user.role
  form.is_active = user.is_active
  dialogVisible.value = true
}

async function handleSubmit() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    if (editingId.value) {
      const payload: UserUpdatePayload = {
        full_name: form.full_name,
        role: form.role,
        is_active: form.is_active,
      }
      if (form.password) payload.password = form.password
      await client.put(`/admin/users/${editingId.value}`, payload)
      ElMessage.success('用户已更新')
    } else {
      const payload: UserCreatePayload = {
        email: form.email,
        full_name: form.full_name,
        password: form.password,
        role: form.role,
      }
      await client.post('/admin/users', payload)
      ElMessage.success('用户已创建')
    }
    dialogVisible.value = false
    await fetchUsers()
  } catch (err: any) {
    ElMessage.error(err.response?.data?.detail || '操作失败')
  } finally {
    submitting.value = false
  }
}

async function handleDelete(user: User) {
  await ElMessageBox.confirm(`确认删除用户 ${user.full_name}？`, '提示', { type: 'warning' })
  try {
    await client.delete(`/admin/users/${user.id}`)
    ElMessage.success('用户已删除')
    await fetchUsers()
  } catch {
    ElMessage.error('删除失败')
  }
}

async function toggleActive(user: User) {
  try {
    await client.put(`/admin/users/${user.id}`, { is_active: !user.is_active })
    ElMessage.success(user.is_active ? '已禁用' : '已启用')
    await fetchUsers()
  } catch {
    ElMessage.error('操作失败')
  }
}

onMounted(() => fetchUsers())
</script>

<template>
  <div class="user-management">
    <el-card shadow="never">
      <template #header>
        <div class="card-header">
          <span style="font-weight: 600">用户管理</span>
          <el-button type="primary" :icon="Plus" @click="openCreateDialog">新建用户</el-button>
        </div>
      </template>

      <el-table v-loading="loading" :data="users" stripe style="width: 100%">
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="email" label="邮箱" min-width="200" />
        <el-table-column prop="full_name" label="姓名" width="150" />
        <el-table-column prop="role" label="角色" width="100">
          <template #default="{ row }">
            <el-tag
              :type="row.role === 'admin' ? 'danger' : row.role === 'regional_manager' ? 'warning' : 'info'"
              size="small"
            >
              {{ roleLabel(row.role) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="is_active" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'danger'" size="small">
              {{ row.is_active ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="160" />
        <el-table-column label="操作" width="240" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="openEditDialog(row)">编辑</el-button>
            <el-button size="small" :type="row.is_active ? 'warning' : 'success'" @click="toggleActive(row)">
              {{ row.is_active ? '禁用' : '启用' }}
            </el-button>
            <el-button size="small" type="danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- Create/Edit Dialog -->
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="500px" destroy-on-close>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="form.email" :disabled="!!editingId" placeholder="用户邮箱" />
        </el-form-item>
        <el-form-item label="姓名" prop="full_name">
          <el-input v-model="form.full_name" placeholder="用户姓名" />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input
            v-model="form.password"
            type="password"
            show-password
            :placeholder="editingId ? '留空则不修改' : '请输入密码'"
          />
        </el-form-item>
        <el-form-item label="角色" prop="role">
          <el-select v-model="form.role" placeholder="选择角色">
            <el-option v-for="r in roleOptions" :key="r.value" :label="r.label" :value="r.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态" v-if="editingId">
          <el-switch v-model="form.is_active" active-text="启用" inactive-text="禁用" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped lang="scss">
.user-management {
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
}
</style>
