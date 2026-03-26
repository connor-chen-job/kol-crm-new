# KOL CRM — Agent 自动化开发流程

> 本项目采用全 Agent 自动化开发模式，人工只需提需求，AI Agent 负责规划、实现、测试、审查、部署全流程。

---

## 目录

- [快速开始](#快速开始)
- [整体架构](#整体架构)
- [开发阶段流程](#开发阶段流程)
- [CI/CD 流程](#cicd-流程)
- [质量保障体系](#质量保障体系)
- [可用命令速查](#可用命令速查)
- [新成员 Onboarding](#新成员-onboarding)
- [常见问题](#常见问题)

---

## 快速开始

### 提一个需求，Agent 完成所有事情

```bash
# 1. 打开 Claude Code，进入项目目录
cd kol-crm-new

# 2. 告诉 Agent 你要什么
/dev-feature 新增 KOL 批量导入功能
```

Agent 会自动完成：规划 → 编码 → 写测试 → Lint → 跑测试 → 代码审查 → 创建 PR → 等待 CI 通过。

你只需要在关键节点确认（方案确认、合并确认）。

---

## 整体架构

```
┌─────────────────────────────────────────────────────────┐
│                    用户提需求                              │
└──────────────────────┬──────────────────────────────────┘
                       ▼
┌─────────────────────────────────────────────────────────┐
│              开发阶段（Agent 本地执行）                     │
│                                                         │
│  Phase 1: PLAN ─── Explore Agent 扫描代码库               │
│      ↓              ↓                                    │
│      └── 方案确认 ← 用户                                  │
│      ↓                                                   │
│  Phase 2: IMPL ─── 编写业务代码                           │
│      ↓                                                   │
│  Phase 3: TEST ─── Tester Agent 编写测试                  │
│      ↓                                                   │
│  Phase 4: LINT ─── ruff / eslint / prettier 检查         │
│      &  TEST ───── pytest / vitest 验证                  │
│      ↓                                                   │
│  Phase 5: REVIEW ── 4 个专业 Reviewer 并行审查            │
│      │  ├── Security Reviewer (安全)                     │
│      │  ├── Correctness Reviewer (正确性)                │
│      │  ├── Testing Reviewer (测试覆盖)                  │
│      │  └── Maintainability Reviewer (可维护性)          │
│      ↓                                                   │
│  Phase 6: PR ───── 创建 Pull Request                     │
└──────────────────────┬──────────────────────────────────┘
                       ▼
┌─────────────────────────────────────────────────────────┐
│              CI 阶段（GitHub Actions 自动触发）            │
│                                                         │
│  ┌──────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ Lint │→│ Backend Tests │  │Frontend Tests│          │
│  └──────┘  │ pytest + cov │  │vitest + build│          │
│            └──────────────┘  └──────────────┘          │
│  ┌───────────────┐  ┌──────────────┐                    │
│  │ Security Scan │  │  AI Review   │                    │
│  │pip-audit, npm │  │Claude API审查│                    │
│  └───────────────┘  └──────────────┘                    │
│            ↓ 全部通过                                     │
└──────────────────────┬──────────────────────────────────┘
                       ▼
┌─────────────────────────────────────────────────────────┐
│              部署阶段（自动触发）                           │
│                                                         │
│  SSH → git pull → docker compose build → 健康检查        │
│                                    ↓ 失败则自动回滚       │
└─────────────────────────────────────────────────────────┘
```

---

## 开发阶段流程

### Phase 1: PLAN — 需求分析与方案设计

Agent 收到需求后：
1. 创建功能分支（`feat/xxx`, `fix/xxx`）
2. 扫描代码库，识别涉及的文件和模块
3. 输出实施方案和影响范围
4. **暂停，等待用户确认方案**

### Phase 2: IMPL — 代码实现

按分层架构依次实现：

| 层级 | 目录 | 内容 |
|------|------|------|
| 数据层 | `backend/app/models/` | ORM 模型 + Alembic 迁移 |
| Schema 层 | `backend/app/schemas/` | Pydantic 请求/响应模型 |
| Service 层 | `backend/app/services/` | 业务逻辑 |
| API 层 | `backend/app/api/` | 路由 + 权限控制 |
| 前端类型 | `frontend/src/types/` | TypeScript 接口 |
| API 客户端 | `frontend/src/api/` | Axios 请求 |
| 状态管理 | `frontend/src/stores/` | Pinia Store |
| 页面/组件 | `frontend/src/views/` | Vue 组件 |

### Phase 3: WRITE TESTS — 编写测试（强制）

**任何新增/修改的业务逻辑都必须有对应测试。**

| 代码变更 | 对应测试 |
|---------|---------|
| 新 API endpoint | `backend/tests/test_<module>.py` — 覆盖 200/401/403/422/404 |
| 修改 API 行为 | 更新已有测试或新增回归测试 |
| 新 Service 函数 | 测试成功路径 + 异常路径 |
| 新 Store action | `frontend/src/stores/__tests__/<name>.test.ts` |
| Bug 修复 | 先写复现 bug 的测试，再修复 |

**可跳过测试的情况：** 纯配置变更、文档变更、纯 CSS 调整、依赖版本升级。

### Phase 4: LINT & TEST — 本地验证

Agent 依次运行：

```bash
# 后端
ruff check . && ruff format --check .    # Lint + 格式检查
pytest -v --cov=app --cov-fail-under=40  # 测试 + 覆盖率 ≥ 40%

# 前端
npm run lint && npm run format:check     # ESLint + Prettier
npm run test                             # Vitest 单元测试
npm run type-check                       # TypeScript 类型检查
npm run build                            # 生产构建验证
```

失败时 Agent 自动修复并重试，最多 3 轮。

### Phase 5: CODE REVIEW — 多维度自动审查

**并行启动 4 个专业 Reviewer Agent：**

| Reviewer | 检查内容 | 级别 |
|----------|---------|------|
| **Security Reviewer** | 认证/授权缺失、region_filter 数据隔离、注入/XSS/IDOR、硬编码密钥 | 必须通过 |
| **Correctness Reviewer** | 逻辑错误、边界条件、async/await 正确性、错误处理 | 必须通过 |
| **Testing Reviewer** | 测试覆盖完整性、断言有效性、遗漏边界场景 | 必须通过 |
| **Maintainability Reviewer** | 过度抽象、死代码、命名清晰度、模块耦合 | 建议 |

审查发现 BLOCKING 问题 → Agent 修复 → 重新验证。

### Phase 6: COMMIT & PR — 提交代码

```bash
git push -u origin feat/xxx
gh pr create --title "feat: 描述" --body "..."
```

**Push 前有 Hook 自动拦截**，检查 Agent 是否完成了写测试、跑测试、跑 Lint。未完成则阻断推送。

---

## CI/CD 流程

### CI — 5 道自动化质量门禁

PR 提交后自动触发，所有 Gate 必须通过才能合并：

| Gate | 内容 | 耗时 |
|------|------|------|
| **Lint** | ruff (后端) + ESLint + Prettier (前端) | ~30s |
| **Backend Tests** | pytest + PostgreSQL 16 + Redis 7 + 覆盖率 ≥ 40% | ~50s |
| **Frontend Tests** | TypeScript 检查 + Vitest + Vite 构建 | ~50s |
| **Security Scan** | pip-audit + npm audit | ~30s |
| **AI Review** | Claude API 自动审查 PR diff（安全/正确性） | ~30s |

### CD — 自动部署（带回滚）

CI 全部通过后自动触发部署：

```
保存当前版本 → git pull → docker compose build → 健康检查
                                                  ↓
                                        通过 → 部署完成
                                        失败 → 自动回滚到上一版本
```

健康检查内容：
- Backend: HTTP `/health` 端点可访问
- Frontend: 页面可加载
- 检查 6 次，每次间隔 5 秒

---

## 质量保障体系

### 三层防线

```
第一层: 开发阶段 (Agent 本地)
├── CLAUDE.md 规范约束 → Agent 知道必须写测试
├── Pre-push Hook → 拦截未测试的代码
├── 4 个专业 Reviewer Agent → 安全/正确性/测试/可维护性
└── Lint + Test + Coverage → 本地全部通过

第二层: CI 阶段 (GitHub Actions)
├── Lint Gate → 格式/风格问题
├── Test Gate → 测试通过 + 覆盖率
├── Security Gate → 依赖漏洞扫描
└── AI Review Gate → Claude API 审查

第三层: 部署阶段
├── 健康检查 → 服务是否正常响应
└── 自动回滚 → 检查失败恢复到上一版本
```

### 安全规则（自动执行）

| 规则 | 强制方式 |
|------|---------|
| 新 API 必须有认证 | Security Reviewer + AI Review |
| 数据查询必须有 region_filter | Security Reviewer |
| 禁止硬编码密钥 | Write/Edit Hook + ruff S105 |
| 禁止 SQL 字符串拼接 | Security Reviewer + ruff S608 |
| 禁止 force push | settings.json deny 规则 |
| 禁止删除数据卷 | settings.json deny 规则 |

---

## 可用命令速查

### 开发流程命令

| 命令 | 用途 | 典型场景 |
|------|------|---------|
| `/dev-feature <需求>` | **完整开发流程**（规划→编码→测试→审查→PR） | 新功能开发 |
| `/plan-feature <需求>` | 仅做需求分析和方案设计 | 复杂需求先规划再开发 |
| `/code-review` | 独立代码审查（4 个 Reviewer 并行） | 手动触发审查 |
| `/run-tests` | 运行完整质量检查（lint + test） | 开发中途验证 |

### 运维命令

| 命令 | 用途 | 典型场景 |
|------|------|---------|
| `/deploy` | 构建并部署到生产环境 | 手动部署 |
| `/verify` | 部署后验收（功能/安全/回归） | 上线后验证 |
| `/db-migrate` | 数据库迁移管理 | 建表/改表 |

### 代码质量命令（手动执行）

```bash
# 后端
cd backend
ruff check .              # Lint 检查
ruff format .             # 自动格式化
pytest -v                 # 运行测试（含覆盖率）

# 前端
cd frontend
npm run lint              # ESLint 检查
npm run lint:fix          # 自动修复
npm run format:check      # Prettier 检查
npm run format            # 自动格式化
npm run test              # Vitest 单元测试
npm run type-check        # TypeScript 检查
```

---

## 新成员 Onboarding

### 第 1 步：克隆项目

```bash
git clone git@github.com:bgw-dev-peak/kol-crm-new.git
cd kol-crm-new
```

### 第 2 步：打开 Claude Code

用 Claude Code 打开项目目录，以下配置自动加载：

| 配置 | 来源 | 作用 |
|------|------|------|
| 项目架构 + 开发规范 | `CLAUDE.md` | Agent 了解技术栈和工作流 |
| 权限控制 + Hooks | `.claude/settings.json` | 自动拦截危险操作和未测试代码 |
| 7 个开发技能 | `.claude/skills/` | `/dev-feature` 等 slash 命令 |
| 4 个专业 Agent | `.claude/agents/` | tester/reviewer/explorer/deployer |
| 编码规范 | `.claude/rules/` | 后端/前端/安全规范自动遵循 |

### 第 3 步：开始开发

```
/dev-feature 你的需求描述
```

Agent 自动走完全流程。你只需要在两个节点确认：
1. **方案确认** — Agent 展示实施计划，你确认后继续
2. **合并确认** — PR 创建并 CI 通过后，你确认是否合并

### 第 4 步：（可选）本地环境

如需本地调试：

```bash
# Docker 一键启动
docker compose up -d

# 或手动启动
cd backend && pip install -e ".[dev]" && uvicorn app.main:app --reload
cd frontend && npm install && npm run dev
```

---

## 常见问题

### Q: Agent 写的测试质量不够怎么办？

Testing Reviewer Agent 会检查测试覆盖和断言有效性。如果测试只是"凑覆盖率"，Reviewer 会标记为 BLOCKING 并要求改进。CI 中的 AI Review 也会检查测试质量。

### Q: 多个人同时开发同一模块会冲突吗？

每个 Agent 在独立分支上工作，通过 PR 合并。Git 的合并机制自动处理冲突。CI 的并发控制确保同一分支只有一个运行中的检查。

### Q: CI 失败了怎么办？

Agent 会收到失败信息并自动修复。如果 3 轮修复后仍失败，会报告给用户定位问题。

### Q: 如何跳过 AI Review？

AI Review 仅在 PR 场景触发。如果 `ANTHROPIC_API_KEY` 未配置，AI Review 自动跳过不阻塞。

### Q: 部署失败会影响线上吗？

不会。部署脚本在健康检查失败时自动回滚到上一个正常版本，全程无需人工干预。

### Q: 没有 GitHub Pro，分支保护怎么办？

目前通过 CLAUDE.md 规范 + pre-push Hook 约束 Agent 走 PR 流程。所有 Agent 读到项目规范后都会遵循"创建分支→PR→CI→合并"的流程。升级 GitHub Pro 后可启用硬性分支保护。

### Q: 需要手动部署怎么做？

```
/deploy
```

Agent 会执行预检、构建、部署、健康检查全流程，关键节点暂停等你确认。
