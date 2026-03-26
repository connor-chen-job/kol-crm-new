---
paths:
  - "kol-crm-new/backend/alembic/**/*.py"
  - "kol-crm-new/backend/app/models/**/*.py"
  - "kol-crm-new/backend/app/database.py"
---

# 数据库 & 迁移规范

## SQLAlchemy
- 使用 SQLAlchemy 2.0 风格 (select, insert, update 语句)
- 连接池: pool_size=20, max_overflow=10 (已在 database.py 配置)
- URL scheme 必须为 `postgresql+asyncpg://`

## Alembic 迁移
- 每次 model 变更后生成迁移: `alembic revision --autogenerate -m "描述"`
- 迁移文件命名格式: `YYYY_MM_DD_HHMM-描述.py`
- 生成后必须人工审查迁移脚本，特别关注:
  - 是否有意外的 drop table/column
  - 大表的 ALTER 是否需要分步执行
  - 数据迁移是否正确
- 生产环境迁移前必须备份数据库
- 不要手动编辑已应用的迁移文件

## 数据模型约定
- 主键: `id = Column(UUID, primary_key=True, default=uuid.uuid4)`
- 审计字段: `created_at`, `updated_at` (DateTime with timezone)
- 软删除: 如需要使用 `is_active` 字段而非物理删除
- 索引: 高频查询字段添加索引 (region_id, platform, status)
- 唯一约束: email, (kol_id + platform) 等业务唯一性

## 10 张核心表
users, regions, kols, kol_platforms, campaigns, collaborations, campaign_links, link_metrics, affiliates, crawl_jobs
