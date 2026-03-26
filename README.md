# KOL CRM System

KOL（关键意见领袖）客户关系管理系统 — 管理 KOL 数据池、追踪宣发合作、多维筛选评分、分级权限控制。

采用 **Agent 自动化开发模式**，人工只需提需求，AI Agent 完成规划、实现、测试、审查、部署全流程。

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | Vue 3 + TypeScript + Vite + Element Plus + Tailwind CSS + Pinia |
| 后端 | Python 3.11+ / FastAPI + SQLAlchemy 2.0 (async) + asyncpg + Pydantic 2.x |
| 数据库 | PostgreSQL 16 + Redis 7 |
| 异步任务 | Celery 5.4 + Redis Broker + Beat 定时调度 |
| CI/CD | GitHub Actions (lint + test + security + AI review → auto deploy) |
| 部署 | Docker Compose + Caddy (auto-SSL) + Nginx (SPA) + Gunicorn |

## 功能模块

| 模块 | 说明 |
|------|------|
| KOL 数据池 | 手动录入 + 爬虫抓取（Twitter/YouTube/Instagram/Telegram），多平台数据聚合 |
| 宣发合作 | 合作状态流转（identified → contacted → negotiating → agreed → published → paid） |
| 链接追踪 | 记录发布链接，追踪转赞评、阅读量，生成宣发效果报告 |
| 多维筛选 | 按区域、赛道、粉丝量、互动率、质量评分、合作状态筛选 |
| 权限管理 | 四级角色（admin / regional_manager / bd_fulltime / bd_parttime），区域数据隔离 |
| AI 初筛 | 基于 Anthropic/OpenAI API 的 KOL 质量自动评分 |
| 活动管理 | Campaign 创建、KOL 分配、预算跟踪、效果报告 |

## 快速开始

### 环境要求

- Docker & Docker Compose
- Node.js 20+ (前端开发)
- Python 3.11+ (后端开发)

### Docker 一键启动

```bash
git clone git@github.com:bgw-dev-peak/kol-crm-new.git
cd kol-crm-new
cp .env.example .env
docker compose up -d
```

### 访问地址

| 服务 | 地址 |
|------|------|
| 前端 | http://localhost:3000 |
| 后端 API | http://localhost:8000 |
| Swagger 文档 | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |

### 本地开发

```bash
# 后端
cd backend && pip install -e ".[dev]" && uvicorn app.main:app --reload --port 8000

# 前端
cd frontend && npm install && npm run dev

# Worker
cd worker && celery -A main:celery_app worker --beat --loglevel=info
```

### 默认账户

首次启动自动创建管理员 `admin@kol-crm.com`（密码见 `seed.py`，请立即修改）。

## 项目结构

```
kol-crm-new/
├── .claude/                     # Agent 开发配置（自动加载）
│   ├── agents/                  # 专业 Agent（explorer, tester, reviewer, deployer）
│   ├── rules/                   # 编码规范（backend, frontend, security）
│   ├── skills/                  # Slash 命令（dev-feature, code-review, run-tests 等）
│   └── settings.json            # 权限控制 + Hooks
├── .github/
│   ├── workflows/
│   │   ├── ci.yml               # CI: lint → test → security → AI review
│   │   └── deploy.yml           # CD: 自动部署 + 健康检查 + 回滚
│   └── scripts/
│       └── ai_review.py         # Claude API 自动代码审查
├── backend/
│   ├── app/
│   │   ├── main.py              # 应用入口, CORS, lifespan
│   │   ├── config.py            # Pydantic Settings
│   │   ├── database.py          # async SQLAlchemy engine + session
│   │   ├── models/              # ORM 模型
│   │   ├── schemas/             # Pydantic 请求/响应模型
│   │   ├── api/                 # 路由处理器
│   │   ├── services/            # 业务逻辑层
│   │   ├── crawler/             # 爬虫模块
│   │   └── utils/               # 工具函数
│   ├── alembic/                 # 数据库迁移
│   └── tests/                   # pytest 测试
├── frontend/
│   └── src/
│       ├── views/               # 页面组件
│       ├── components/          # 复用组件
│       ├── stores/              # Pinia 状态管理
│       ├── api/                 # Axios 请求层
│       ├── router/              # 路由 + 鉴权守卫
│       ├── types/               # TypeScript 类型
│       └── i18n/                # 国际化（中/英）
├── worker/                      # Celery 异步任务
├── docs/                        # 项目文档
│   └── agent-development-workflow.md  # Agent 开发流程详细文档
├── docker-compose.yml           # 开发环境
├── docker-compose.prod.yml      # 生产环境
├── CLAUDE.md                    # Agent 项目指南
└── deploy.sh                    # 手动部署脚本
```

## Agent 开发流程

本项目采用全 Agent 自动化开发。任何人 clone 项目后，用 Claude Code 打开即可使用完整流程。

### 开发一个功能

```
/dev-feature 新增 KOL 批量导入功能
```

Agent 自动执行 6 个阶段：

```
PLAN → IMPL → WRITE TESTS → LINT & TEST → CODE REVIEW → PR
```

### 可用命令

| 命令 | 用途 |
|------|------|
| `/dev-feature <需求>` | 完整开发流程（规划→编码→测试→审查→PR） |
| `/plan-feature <需求>` | 需求分析和方案设计 |
| `/code-review` | 多维度代码审查（安全/正确性/测试/可维护性） |
| `/run-tests` | 运行 lint + 测试 + 覆盖率检查 |
| `/deploy` | 构建并部署到生产 |
| `/verify` | 部署后验收 |
| `/db-migrate` | 数据库迁移管理 |

### 质量保障

| 层级 | 机制 |
|------|------|
| 开发阶段 | 强制写测试 + 4 个专业 Reviewer Agent 并行审查 + Pre-push Hook |
| CI 阶段 | Lint + 测试覆盖率 + 安全扫描 + AI 代码审查 |
| 部署阶段 | 健康检查 + 失败自动回滚 |

> 详细流程文档见 [docs/agent-development-workflow.md](docs/agent-development-workflow.md)

## API 概览

所有 API 路由前缀 `/api/v1`：

| 模块 | 路径 | 说明 |
|------|------|------|
| 认证 | `/auth` | 登录、刷新 Token、当前用户 |
| 用户 | `/users` | 用户管理（管理员） |
| KOL | `/kols` | KOL 池 CRUD + 多维筛选 + 平台数据 |
| 活动 | `/campaigns` | 宣发活动管理 + 效果报告 |
| 合作 | `/collaborations` | 合作流程状态管理 |
| Affiliate | `/affiliates` | Affiliate 管理 |
| 爬虫 | `/crawler` | 爬虫任务管理（admin only） |
| 区域 | `/regions` | 区域管理 |
| 报告 | `/reports` | Dashboard + 数据报告 |

## 环境变量

| 变量 | 必填 | 说明 |
|------|------|------|
| `DATABASE_URL` | Yes | `postgresql+asyncpg://user:pass@db:5432/kol_crm` |
| `REDIS_URL` | Yes | `redis://redis:6379/0` |
| `SECRET_KEY` | Yes | JWT 签名密钥（`openssl rand -hex 32`） |
| `POSTGRES_USER/PASSWORD/DB` | Yes | Docker PostgreSQL 配置 |
| `DOMAIN` | Prod | 生产域名（Caddy auto-SSL） |
| `AI_API_KEY` | No | Anthropic/OpenAI API Key（AI 初筛） |
| `AI_PROVIDER` | No | `anthropic`（默认）或 `openai` |
| `KAITO_API_KEY` | No | Kaito Yaps API（Twitter 数据） |
| `YOUTUBE_API_KEY` | No | YouTube Data API v3 |

## 生产部署

```bash
# 配置生产环境
cp .env.prod.example .env.prod
openssl rand -hex 32  # 生成 SECRET_KEY

# 部署
./deploy.sh
```

生产架构：
```
Caddy (auto-SSL, :443)
  ├── /api/* → Backend (Gunicorn + 4 Uvicorn workers, :8000)
  └── /* → Frontend (Nginx, static files)
PostgreSQL 16 (pgdata volume)
Redis 7 (session + cache + Celery broker)
Celery Worker + Beat (爬虫调度、指标计算)
```

## License

Private / Internal Use
