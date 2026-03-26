---
name: dev-feature
description: 完整功能开发流程 — 从需求到实现、测试、审查、提交的全流程。集成 compound-engineering 专业 agent 保障代码质量
disable-model-invocation: true
allowed-tools: Read, Grep, Glob, Agent, Bash, Edit, Write
---

# 全流程功能开发

需求: **$ARGUMENTS**

按照以下流程执行完整的功能开发。每个 Phase 必须完成后才能进入下一个。

---

## Phase 1: PLAN — 需求分析与方案设计

1. 创建功能分支: `git checkout -b feat/<short-name>`
2. 使用 **Explore agent** 快速扫描代码库，识别涉及的文件和模块
3. 列出实施步骤和影响范围
4. **询问用户确认方案后继续**

---

## Phase 2: IMPL — 代码实现

### 2.1 数据层变更 (如需)
- 修改 `backend/app/models/` 中的 ORM 模型
- 生成 Alembic migration: `alembic revision --autogenerate -m "描述"`
- 审查生成的迁移脚本

### 2.2 后端实现
- Pydantic schemas (`backend/app/schemas/`)
- Service 层业务逻辑 (`backend/app/services/`)
- API 路由和权限 (`backend/app/api/`)
- 在 `api/router.py` 注册新路由

### 2.3 前端实现
- TypeScript 类型 (`frontend/src/types/`)
- API 请求函数 (`frontend/src/api/`)
- Pinia Store (`frontend/src/stores/`)
- Vue 页面/组件 (`frontend/src/views/`, `frontend/src/components/`)
- 路由注册 (`frontend/src/router/index.ts`)

### 2.4 Worker 任务 (如需)
- 任务定义 (`worker/tasks/`)
- Beat 调度配置 (`worker/main.py`)

---

## Phase 3: WRITE TESTS — 编写测试 (MANDATORY)

**新增/修改的业务逻辑必须有对应测试。这是强制步骤，不可跳过。**

### 3.1 后端测试
为每个新增/修改的 API endpoint 编写测试，覆盖:
- 正常路径 (200/201)
- 未认证 (401)
- 无权限 (403)
- 参数校验 (422)
- 边界条件 (404/409)

使用 **tester agent** 编写测试文件到 `backend/tests/test_<module>.py`

### 3.2 前端测试
为新增的 store action/getter 编写 vitest 测试到 `frontend/src/<path>/__tests__/<name>.test.ts`

---

## Phase 4: LINT & TEST — 本地验证

顺序执行，全部通过才能继续:

```bash
# 后端 lint
cd kol-crm-new/backend
ruff check . && ruff format --check .

# 后端测试 (含覆盖率)
pytest -v --cov=app --cov-fail-under=40

# 前端 lint
cd kol-crm-new/frontend
npm run lint && npm run format:check

# 前端测试 + 构建
npm run test && npm run type-check && npm run build
```

**失败处理:** 自动修复 → 重试，最多 3 轮。超过则报告给用户。

---

## Phase 5: CODE REVIEW — 多维度自动审查

**并行启动以下 compound-engineering 专业 reviewer agent 审查变更代码:**

### 5.1 安全审查 (BLOCKING)
使用 `compound-engineering:review:security-reviewer` agent:
- 认证/授权检查
- region_filter 数据隔离
- 注入/XSS/IDOR 风险
- 硬编码密钥检测

### 5.2 正确性审查 (BLOCKING)
使用 `compound-engineering:review:correctness-reviewer` agent:
- 逻辑错误和边界条件
- 状态管理 bug
- 错误传播和异常处理
- 意图 vs 实现不匹配

### 5.3 测试审查 (BLOCKING)
使用 `compound-engineering:review:testing-reviewer` agent:
- 测试覆盖是否完整
- 断言是否有效
- 是否遗漏边界场景
- 测试是否与实现过度耦合

### 5.4 可维护性审查 (NON-BLOCKING)
使用 `compound-engineering:review:maintainability-reviewer` agent:
- 过度抽象 / 不必要的间接层
- 死代码 / 未使用的导入
- 命名清晰度

### 5.5 审查结果处理
- **BLOCKING 问题**: 必须修复后重新跑 Phase 4-5
- **NON-BLOCKING 问题**: 记录但不阻塞，列入输出报告

---

## Phase 6: COMMIT & PR — 提交并创建 PR

### 6.1 提交代码
```bash
git add <changed-files>
git commit -m "<type>: <description>"
```

### 6.2 推送并创建 PR
```bash
git push -u origin feat/<short-name>
gh pr create --title "<type>: <description>" --body "$(cat <<'EOF'
## Summary
- <what changed>

## Tests
- <test files added/modified>
- Backend: X passed
- Frontend: X passed

## Review
- Security: PASS
- Correctness: PASS
- Testing: PASS

🤖 Generated with Claude Code
EOF
)"
```

### 6.3 等待 CI
```bash
gh pr checks <pr-number> --watch
```

CI 通过后通知用户：PR 已就绪，可合并。

---

## 完成输出

```markdown
## 开发完成报告

### 变更摘要
- 新增/修改文件列表
- 功能说明

### 测试结果
| 测试类型 | 状态 | 详情 |
|---------|------|------|
| 后端 pytest | PASS/FAIL | X passed, Y failed |
| 前端 vitest | PASS/FAIL | X passed |
| 前端 type-check | PASS/FAIL | ... |
| 前端 build | PASS/FAIL | ... |

### 代码审查
| 审查维度 | 状态 | 发现 |
|---------|------|------|
| 安全 | PASS/FAIL | ... |
| 正确性 | PASS/FAIL | ... |
| 测试覆盖 | PASS/FAIL | ... |
| 可维护性 | INFO | ... |

### PR
- URL: <pr-url>
- CI 状态: PASS/PENDING

### 待确认
- 是否合并? (`gh pr merge --squash`)
- 是否需要部署? (执行 /deploy)
```
