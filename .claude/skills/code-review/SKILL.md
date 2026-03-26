---
name: code-review
description: 多维度代码审查 — 并行启动 compound-engineering 专业 reviewer agent 进行安全/正确性/测试/可维护性审查
disable-model-invocation: true
allowed-tools: Read, Grep, Glob, Bash, Agent
context: fork
---

# 代码审查

审查范围: **$ARGUMENTS** (默认: 所有未提交的变更)

## Step 1: 获取变更

```bash
cd kol-crm-new
git diff --name-only          # 未暂存
git diff --cached --name-only # 已暂存
git diff HEAD --stat          # 变更统计
```

逐个读取变更文件的完整内容，理解改动上下文。

## Step 2: 并行启动专业 Reviewer

**同时启动以下 compound-engineering reviewer agent（使用 Agent 工具并行调用）:**

### 2.1 安全审查 (BLOCKING)
启动 `compound-engineering:review:security-reviewer` agent:
- 新 API 端点是否有认证 (`Depends(get_current_user)`)
- 新 API 端点是否有授权 (`require_role()`)
- 数据查询是否有区域过滤 (`region_filter()`)
- SQL 注入 / XSS / IDOR 风险
- 硬编码密钥检测
- 日志是否泄露敏感信息

### 2.2 正确性审查 (BLOCKING)
启动 `compound-engineering:review:correctness-reviewer` agent:
- 逻辑错误、边界条件
- async/await 正确性
- HTTP 状态码是否匹配
- 错误传播和异常处理
- 前后端接口对齐

### 2.3 测试覆盖审查 (BLOCKING)
启动 `compound-engineering:review:testing-reviewer` agent:
- 新代码是否有对应测试
- 测试断言是否有效
- 是否遗漏关键场景
- 测试与实现的耦合度

### 2.4 可维护性审查 (NON-BLOCKING)
启动 `compound-engineering:review:maintainability-reviewer` agent:
- 过度抽象、不必要的间接层
- 死代码、未使用的导入
- 命名清晰度
- 模块间不必要的耦合

### 2.5 性能审查 (条件触发)
仅当变更涉及数据库查询、循环处理、缓存层时，启动 `compound-engineering:review:performance-reviewer` agent:
- N+1 查询
- 缺失索引
- 内存密集操作

## Step 3: 汇总审查结果

收集所有 reviewer 的输出，分类汇总:

```markdown
## 审查结果: PASS / NEEDS_FIX

### 🔴 必须修复 (BLOCKING)
来源: [security/correctness/testing]
- 文件:行号 — 问题描述

### 🟡 建议改进 (NON-BLOCKING)
来源: [maintainability/performance]
- 文件:行号 — 建议

### ✅ 审查通过项
- 安全: PASS/FAIL
- 正确性: PASS/FAIL
- 测试覆盖: PASS/FAIL
- 可维护性: X 条建议
- 性能: PASS/SKIP
```

## Step 4: 处理审查结果

- **有 BLOCKING 问题**: 逐一修复，修复后重新运行 lint + test，然后重新审查变更部分
- **仅 NON-BLOCKING**: 记录到 PR 描述中，不阻塞提交
- **全部 PASS**: 可以进入提交阶段
