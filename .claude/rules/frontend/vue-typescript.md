---
paths:
  - "kol-crm-new/frontend/src/**/*.vue"
  - "kol-crm-new/frontend/src/**/*.ts"
---

# 前端 Vue 3 + TypeScript 编码规范

## Vue 组件
- 使用 `<script setup lang="ts">` 组合式 API
- 组件命名: PascalCase (文件名和模板中一致)
- Props 使用 `defineProps<T>()` 带类型声明
- Emits 使用 `defineEmits<T>()`
- 避免 Options API

## 状态管理 (Pinia)
- Store 文件在 `stores/` 目录，使用 `defineStore`
- Store 命名: `use{Feature}Store` (如 `useAuthStore`, `useKOLStore`)
- 异步操作放在 store actions 中，不放在组件里
- 跨组件共享状态用 store，组件内部状态用 `ref`/`reactive`

## API 调用
- 所有 API 请求放在 `api/` 目录对应模块文件中
- 使用 `api/client.ts` 中的 axios 实例 (已配置 auth interceptor 和 401 处理)
- 返回类型使用 `types/` 中定义的接口
- 不在组件中直接使用 axios

## TypeScript
- 所有新代码必须有类型标注
- 接口定义放在 `types/` 目录，按模块组织
- 避免使用 `any`，必要时用 `unknown` 后做类型收窄
- 枚举值与后端保持一致

## UI 组件
- 使用 Element Plus 组件库 (el-button, el-table, el-form 等)
- 中文 locale 已全局配置
- 布局使用 Tailwind CSS utility classes
- 表单校验使用 Element Plus 内置验证规则

## 路由
- 新页面在 `router/index.ts` 注册
- 需要认证的页面: meta.requiresAuth = true (默认)
- 需要管理员权限: meta.requiresAdmin = true
- 路由守卫已在 `beforeEach` 中处理认证检查
