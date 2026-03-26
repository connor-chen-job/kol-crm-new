---
name: db-migrate
description: 数据库迁移操作 — 创建、应用、回退 Alembic 迁移
disable-model-invocation: true
allowed-tools: Bash, Read, Edit, Write, Glob
---

# 数据库迁移

操作: **$ARGUMENTS** (示例: "创建 add_kol_tags 迁移" / "应用所有迁移" / "回退一步")

## 创建新迁移

1. 确认 model 变更:
```bash
cd kol-crm-new/backend
git diff app/models/
```

2. 生成迁移:
```bash
alembic revision --autogenerate -m "$0"
```

3. 审查迁移脚本:
- 检查 upgrade() 和 downgrade() 是否正确
- 确认无意外的 drop table/column
- 检查数据类型映射是否正确
- 如有数据迁移需求，手动补充

4. 展示迁移内容给用户确认

## 应用迁移

```bash
cd kol-crm-new/backend
alembic upgrade head
```

## 回退迁移

```bash
cd kol-crm-new/backend
alembic downgrade -1
```

**注意**: 回退前确认是否有数据丢失风险。生产环境回退需用户明确确认。

## 查看迁移状态

```bash
cd kol-crm-new/backend
alembic current    # 当前版本
alembic history    # 迁移历史
```
