# KOL CRM — Agent 开发指南

本文档是 [通用 Agent 工作流](/home/ubuntu/Project/docs/agent-workflow.md) 在 KOL CRM 项目中的具体落地。

---

## 项目技术栈

```
backend/   → FastAPI + SQLAlchemy 2.0 (async) + PostgreSQL 16
frontend/  → Vue 3 + TypeScript + Vite + Element Plus + Pinia + Tailwind CSS
worker/    → Celery 5.4+ + Redis broker
infra/     → Docker Compose + Caddy (reverse proxy) + Nginx (frontend static)
```

---

## Phase 2 项目对照 — 实现阶段的具体操作

### 数据库变更

```bash
cd backend
# 1. 修改 app/models/*.py
# 2. 生成 migration
alembic revision --autogenerate -m "add_xxx_table"
# 3. 审查 alembic/versions/ 下新文件
# 4. 应用
alembic upgrade head
```

### 后端实现

| 子任务 | 目标目录 | 说明 |
|--------|----------|------|
| Schemas | `backend/app/schemas/` | Pydantic 请求/响应模型 |
| Services | `backend/app/services/` | 业务逻辑，调用 models |
| Endpoints | `backend/app/api/` | 路由注册在 `api/router.py` |
| Permissions | `backend/app/utils/permissions.py` | `region_filter()` / `check_data_access()` |

### 前端实现

| 子任务 | 目标目录 | 说明 |
|--------|----------|------|
| API Client | `frontend/src/api/*.ts` | axios 调用 |
| Store | `frontend/src/stores/*.ts` | Pinia 状态 |
| Views | `frontend/src/views/` | 页面组件 |
| Components | `frontend/src/components/` | 复用组件 |
| Router | `frontend/src/router/index.ts` | 路由注册 + `requiresAuth` / `requiresAdmin` |

### Worker 任务

```
worker/tasks/*.py  — 任务定义
worker/main.py     — 显式 import 注册 + beat_schedule 配置
```

---

## Phase 3 项目对照 — 测试命令

```bash
# 后端测试
cd backend && pytest -x -v

# 前端类型检查
cd frontend && npm run type-check

# 前端生产构建
cd frontend && npm run build

# 端到端冒烟
docker compose -f docker-compose.prod.yml up -d --build
curl -s http://localhost:3000                              # 前端
curl -s -X POST http://localhost:3000/api/v1/auth/login \
  -d "username=admin@kol-crm.com&password=admin123456"     # 登录
docker compose -f docker-compose.prod.yml down
```

---

## Phase 4 项目对照 — 部署

```bash
# 构建 + 部署
docker compose -f docker-compose.prod.yml up -d --build

# 验证 6 个服务
docker compose -f docker-compose.prod.yml ps
# 期望: db(healthy) + redis(healthy) + backend + worker + frontend + caddy

# 检查日志
docker compose -f docker-compose.prod.yml logs --tail=20 backend
docker compose -f docker-compose.prod.yml logs --tail=20 worker
```

---

## Phase 5 项目对照 — 回归验收清单

```
□ 登录 → 获取 token
□ GET  /api/v1/kols/          → 200 (KOL 列表)
□ POST /api/v1/kols/          → 201 (创建 KOL)
□ GET  /api/v1/campaigns/     → 200 (Campaign 列表)
□ GET  /api/v1/collaborations/ → 200 (Collaboration 列表)
□ GET  /api/v1/reports/dashboard → 200 (Dashboard)
□ GET  /api/v1/crawler/jobs   → 200 (Crawler, admin only)
□ 前端页面 http://localhost:3000 → 200
□ 安全头 X-Frame-Options: DENY
```

---

## 权限矩阵

```
端点操作            admin  regional_manager  bd_fulltime  bd_parttime
────────────────    ─────  ────────────────  ───────────  ───────────
用户管理 CRUD         ✅         ❌              ❌           ❌
KOL 创建/编辑         ✅         ✅              ✅           ❌
KOL 删除              ✅         ✅              ❌           ❌
KOL 查看/导出         ✅         ✅              ✅           ✅
Campaign 创建/编辑    ✅         ✅              ❌           ❌
Collaboration 写操作  ✅         ✅              ✅           ❌
Crawler 操作          ✅         ❌              ❌           ❌
Reports/Dashboard     ✅         ✅              ❌           ❌
```

---

## 文件变更 Checklist

### 新增 API 端点

```
□ 添加了 require_role() 或 get_current_active_user
□ 单条记录操作使用了 check_data_access() (region 检查)
□ 请求体使用 Pydantic schema (不用 raw dict)
□ 错误响应不暴露内部异常细节
□ 更新字段有白名单 (不直接 setattr 全部字段)
```

### 新增前端页面

```
□ router 中配置了 requiresAuth / requiresAdmin
□ 角色控制了按钮显示 (canCreate / canEdit / canDelete)
□ API 调用有错误处理和 loading 状态
```

### 修改数据库 model

```
□ 生成并审查了 Alembic migration
□ 新字段有合理的 nullable / default
□ 敏感字段不在 response schema 中暴露
```

---

## 实战示例 — "添加 KOL 批量导入, 支持 CSV 上传"

**Phase 1: PLAN**

```
Agent(Explore): 扫描现有代码
  → backend/import_xhunt.py 有 CSV 导入逻辑可参考
  → kol_service.py 已有 create_kol() + export_kols_csv()
  → 前端无文件上传组件

Agent(Plan): 方案输出
  Backend:
    - POST /api/v1/kols/import (UploadFile)
    - kol_service.import_kols_csv(db, file, current_user)
    - 权限: require_role("admin", "regional_manager")
    - CSV 校验: name 必填, 重复 name 跳过, 返回导入统计
  Frontend:
    - KOLList.vue 顶部添加"批量导入"按钮
    - 新建 ImportDialog.vue (el-upload + 结果预览)
    - api/kols.ts 添加 importCSV(file)
  变更范围: 无 DB schema 变更, 无 worker 任务, 5 个文件
```

**Phase 2: IMPL**

```
Agent-A: backend/app/api/kols.py               +15 行 (新端点)
Agent-B: backend/app/services/kol_service.py    +40 行 (导入逻辑)
Agent-C: frontend/src/api/kols.ts               +8 行 (API 调用)
Agent-D: frontend/src/views/kol/KOLList.vue     +5 行 (按钮)
Agent-E: frontend/src/components/ImportDialog.vue  新建
Agent(Reviewer): 审查通过
```

**Phase 3: TEST**

```
test_kol_import.py:
  ├── test_import_valid_csv            → PASS
  ├── test_import_duplicate_skipped    → PASS
  ├── test_import_missing_name_fails   → PASS
  ├── test_import_unauthorized_403     → PASS
  └── test_import_no_file_422         → PASS
npm run type-check                     → PASS
npm run build                          → PASS
```

**Phase 4: DEPLOY**

```
git commit -m "feat: add KOL batch import via CSV upload"
docker compose up -d --build → 6/6 services running
```

**Phase 5: VERIFY**

```
上传 3 条 CSV      → imported: 3   ✅
重复上传           → skipped: 3    ✅
无 token           → 401           ✅
bd_parttime        → 403           ✅
原有 CRUD 正常     → 回归通过      ✅
验收: 5/5 PASS
```
