# KOL CRM System

KOL（关键意见领袖）客户关系管理系统，用于管理 KOL 数据池、追踪宣发合作流程、多维度筛选评分及分级权限控制。

## 技术栈

| 层级 | 技术 |
|---|---|
| 前端 | Vue 3 + TypeScript + Vite + Element Plus |
| 后端 | Python FastAPI + SQLAlchemy (async) + Pydantic |
| 数据库 | PostgreSQL 16 + Redis 7 |
| 异步任务 | Celery + Redis Broker |
| 部署 | Docker Compose |

## 功能模块

### 1. 数据录入与来源
- KOL 信息手动录入
- Affiliate 按区域录入
- AI + 爬虫自动初筛（Twitter / Instagram / TG / YouTube）
- 覆盖字段：联系人、联系方式、合作报价、平台链接

### 2. KOL 数据池
- 通过外部数据源（API / 爬虫）持续抓取并沉淀 KOL 数据
- 形成可查询、可运营的 KOL 池

### 3. 宣发链接追踪
- 记录每次合作发布的文章/帖子链接
- 追踪发布后的数据表现（转赞评变化、阅读量）
- 支持按 KOL、时间、活动维度查询历史宣发记录
- 形成宣发效果报告

### 4. 数据筛选与查询
- 按区域筛选（欧美、东南亚等）
- 按赛道关键词筛选（如 RWA）
- 按粉丝量、互动率筛选
- 按最近发文与项目相关度筛选
- 按 KOL 质量评分筛选

### 5. 合作状态管理
- 跟进状态流转：identified → contacted → negotiating → agreed → content_review → published → paid
- 支持绑定具体发布链接与数据至合作记录
- 支持填表式工作流，BD 可逐步补全信息

### 6. 权限管理
- 分级权限：外部兼职 BD / 全职区域经理 / 管理员
- 数据可按角色和区域部分开放

## 项目结构

```
kol-crm-new/
├── backend/                 # FastAPI 后端
│   ├── app/
│   │   ├── main.py          # 应用入口
│   │   ├── config.py        # 配置管理
│   │   ├── database.py      # 数据库连接
│   │   ├── models/          # ORM 模型
│   │   ├── schemas/         # Pydantic Schema
│   │   ├── api/             # 路由处理器
│   │   ├── services/        # 业务逻辑
│   │   ├── crawler/         # 爬虫模块
│   │   └── utils/           # 工具函数
│   ├── alembic/             # 数据库迁移
│   └── tests/               # 测试
├── frontend/                # Vue 3 前端
│   └── src/
│       ├── views/           # 页面组件
│       ├── components/      # 复用组件
│       ├── stores/          # Pinia 状态管理
│       ├── api/             # API 请求层
│       ├── router/          # 路由配置
│       └── types/           # TypeScript 类型
├── worker/                  # Celery 异步任务
│   └── tasks/               # 任务定义
├── scripts/                 # 脚本工具
├── docker-compose.yml       # 开发环境
└── docker-compose.prod.yml  # 生产环境
```

## 快速开始

### 环境要求

- Docker & Docker Compose
- Node.js 18+ (前端开发)
- Python 3.11+ (后端开发)

### 启动开发环境

```bash
# 1. 克隆仓库
git clone <repo-url>
cd kol-crm-new

# 2. 复制环境变量
cp .env.example .env

# 3. 启动所有服务
docker-compose up -d

# 4. 运行数据库迁移
docker-compose exec backend alembic upgrade head

# 5. 初始化管理员账户
docker-compose exec backend python -m scripts.init_admin
```

### 访问地址

| 服务 | 地址 |
|---|---|
| 前端 | http://localhost:3000 |
| 后端 API | http://localhost:8000 |
| API 文档 | http://localhost:8000/docs |

### 本地开发（不使用 Docker）

```bash
# 后端
cd backend
pip install -e ".[dev]"
uvicorn app.main:app --reload --port 8000

# 前端
cd frontend
npm install
npm run dev
```

## API 概览

所有 API 路由前缀 `/api/v1`：

| 模块 | 路径 | 说明 |
|---|---|---|
| 认证 | `/auth` | 登录、刷新 Token、当前用户 |
| 用户 | `/users` | 用户管理（管理员） |
| KOL | `/kols` | KOL 池 CRUD + 多维筛选 |
| 活动 | `/campaigns` | 宣发活动管理 |
| 合作 | `/collaborations` | 合作流程管理 |
| 链接追踪 | `/campaign-links` | 发布链接与数据追踪 |
| Affiliate | `/affiliates` | Affiliate 管理 |
| 爬虫 | `/crawler/jobs` | 爬虫任务管理 |
| 区域 | `/regions` | 区域管理 |
| 报告 | `/reports` | 数据报告 |

## 数据库表

| 表名 | 说明 |
|---|---|
| users | 用户与权限 |
| regions | 区域划分 |
| kols | KOL 主数据 |
| kol_platforms | KOL 各平台账号数据 |
| campaigns | 宣发活动 |
| collaborations | 合作记录与状态 |
| campaign_links | 发布链接 |
| link_metrics | 链接数据指标（时序） |
| affiliates | Affiliate 数据 |
| crawl_jobs | 爬虫任务记录 |

## 环境变量

参见 `.env.example` 文件，主要配置项：

| 变量 | 说明 | 默认值 |
|---|---|---|
| DATABASE_URL | PostgreSQL 连接串 | postgresql+asyncpg://... |
| REDIS_URL | Redis 连接串 | redis://redis:6379/0 |
| SECRET_KEY | JWT 签名密钥 | - |
| ACCESS_TOKEN_EXPIRE_MINUTES | Token 过期时间 | 30 |
| AI_API_KEY | AI 服务 API Key | - |
| AI_PROVIDER | AI 服务商 (openai/anthropic) | anthropic |

## License

Private / Internal Use
