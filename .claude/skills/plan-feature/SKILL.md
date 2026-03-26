---
name: plan-feature
description: 需求分析与方案设计 — Phase 1 of dev workflow. 拆解需求、分析影响范围、设计实施方案
disable-model-invocation: true
allowed-tools: Read, Grep, Glob, Agent, Bash
---

# Phase 1: PLAN — 需求分析 & 方案设计

对以下需求进行完整的分析和方案设计: **$ARGUMENTS**

## Step 1.1 需求拆解

- 解析需求，拆分为可执行的功能点
- 识别涉及的模块层级（数据层 / Service 层 / API 层 / 前端展示层 / Worker 层）
- 输出结构化需求清单

## Step 1.2 影响分析

使用 Explore agent 扫描代码库，定位所有受影响的文件:
- 数据库 schema 变更 → 是否需要 Alembic migration
- API 接口变更 → 是否需要更新前端调用方
- 权限/角色变更 → 是否需要调整访问控制
- 输出影响范围报告 (files, models, endpoints, components)

## Step 1.3 方案设计

- 设计实现方案，确定技术选型
- 评估风险点和边界条件
- 列出每个文件的具体修改内容
- 输出实施计划 (step-by-step, 文件级 TODO)

## 输出格式

```markdown
## 需求清单
- [ ] 功能点 1
- [ ] 功能点 2

## 影响范围
| 模块 | 文件 | 变更类型 |
|------|------|----------|
| ... | ... | 新增/修改/删除 |

## 实施计划
### Step 1: 数据层
...
### Step 2: 后端
...
### Step 3: 前端
...

## 风险评估
- ...
```

最后暂停，等待用户确认方案后再进入实现阶段。
