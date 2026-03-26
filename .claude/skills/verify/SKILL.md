---
name: verify
description: 线上验收 — 功能验证、安全验证、回归测试。部署后执行
disable-model-invocation: true
allowed-tools: Bash, Read, Grep
---

# Phase 5: VERIFY — 线上验收

验收目标: **$ARGUMENTS**

## Step 1: 功能验收

- 模拟完整用户流程
- 逐项对照需求清单，每项标记 PASS / FAIL
- 通过 curl/API 调用验证新功能端点响应正确

## Step 2: 安全验收

```bash
# 新端点无认证访问 → 应返回 401
curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/api/v1/<new-endpoint>

# 低权限用户访问 → 应返回 403
curl -s -o /dev/null -w "%{http_code}" -H "Authorization: Bearer <low-priv-token>" \
  http://localhost:8000/api/v1/<new-endpoint>

# 安全响应头检查
curl -sI http://localhost:8000/api/v1/auth/me | grep -E "(X-Frame|X-Content-Type|X-XSS)"
```

## Step 3: 回归验收

- 核心登录流程正常
- KOL 列表加载正常
- Dashboard 数据展示正常
- 确认无现有功能被破坏

## Step 4: 验收报告

```markdown
## 验收报告
| 验收项 | 状态 | 备注 |
|--------|------|------|
| 功能 1 | PASS/FAIL | ... |
| 安全: 认证 | PASS/FAIL | ... |
| 安全: 授权 | PASS/FAIL | ... |
| 回归: 登录 | PASS/FAIL | ... |
| 回归: KOL 列表 | PASS/FAIL | ... |

## 已知限制
- ...

## 后续优化建议
- ...
```
