---
name: run-tests
description: 运行完整质量检查 — lint + 后端 pytest + 前端 vitest/type-check/build + 自动修复
disable-model-invocation: true
allowed-tools: Bash, Read, Edit, Write, Agent
---

# Phase 3: TEST — 自动化质量检查

测试范围: **$ARGUMENTS** (默认: all)

## Step 1: Lint 检查

**并行执行后端和前端 lint:**

```bash
# 后端
cd kol-crm-new/backend
ruff check .
ruff format --check .

# 前端
cd kol-crm-new/frontend
npm run lint
npm run format:check
```

Lint 失败 → 自动修复:
```bash
cd kol-crm-new/backend && ruff check . --fix && ruff format .
cd kol-crm-new/frontend && npm run lint:fix && npm run format
```

## Step 2: 后端测试

```bash
cd kol-crm-new/backend
pytest -v --cov=app --cov-report=term-missing --cov-fail-under=40
```

关注:
- 正常路径: 功能正确
- 权限拒绝: 401 (未认证), 403 (无授权)
- 参数校验: 422 (缺失/无效参数)
- 边界条件: 404 (不存在), 409 (重复)
- **覆盖率 >= 40%**

## Step 3: 前端测试

```bash
cd kol-crm-new/frontend
npm run test              # vitest
npm run type-check        # TypeScript 类型检查
npm run build             # 生产构建
```

## Step 4: 测试覆盖分析

使用 **compound-engineering:review:testing-reviewer** agent 检查:
- 新增代码是否有对应测试
- 测试断言是否有效
- 是否遗漏关键边界场景

## 结果汇总

```markdown
## 质量检查结果
| 检查项 | 状态 | 详情 |
|--------|------|------|
| 后端 lint (ruff) | PASS/FAIL | ... |
| 前端 lint (eslint) | PASS/FAIL | ... |
| 前端 format (prettier) | PASS/FAIL | ... |
| 后端 pytest | PASS/FAIL | X passed, Y failed, Z% coverage |
| 前端 vitest | PASS/FAIL | X passed |
| 前端 type-check | PASS/FAIL | ... |
| 前端 build | PASS/FAIL | ... |
| 测试覆盖分析 | PASS/INFO | ... |
```

## 失败处理

测试失败时:
1. 分析失败原因
2. 自动修复 (lint, import, 类型错误, 断言修正)
3. 重新运行测试
4. 最多 3 轮，超过则报告给用户
