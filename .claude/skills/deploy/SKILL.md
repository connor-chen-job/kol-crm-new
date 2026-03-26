---
name: deploy
description: 构建并部署应用到生产环境。包括代码提交、镜像构建、服务启动、健康检查
disable-model-invocation: true
allowed-tools: Read, Bash, Glob
---

# Phase 4: DEPLOY — 构建 & 部署

目标环境: **$ARGUMENTS** (默认: production)

## Step 1: 预检查

- 确认所有测试通过
- 确认 `.env.prod` 文件存在且配置正确
- 确认当前代码状态 (`git status`)

## Step 2: 代码提交

```bash
git add [相关文件]     # 排除 .env, secrets, nohup.out
git status             # 确认提交内容
```

**暂停**: 展示 diff，等待用户确认提交内容和 commit message。

```bash
git commit -m "<type>: <description>"
```

**暂停**: 等待用户确认后 git push。

## Step 3: 生产构建 & 部署

```bash
cd kol-crm-new
docker compose -f docker-compose.prod.yml up -d --build
```

## Step 4: 健康检查

等待服务就绪后验证:
```bash
# 检查所有容器状态
docker compose -f docker-compose.prod.yml ps

# 后端健康检查
curl -sf http://localhost:8000/health

# 前端可达
curl -sf http://localhost/ -o /dev/null

# 检查日志无 ERROR
docker compose -f docker-compose.prod.yml logs --tail=20 backend | grep -i error
```

## Step 5: 部署报告

```markdown
## 部署状态: SUCCESS / FAILED
- 服务状态: [各服务运行状态]
- 健康检查: PASS / FAIL
- 部署时间: YYYY-MM-DD HH:MM
```

## 回滚方案 (部署失败时)

```bash
docker compose -f docker-compose.prod.yml down
git revert HEAD
docker compose -f docker-compose.prod.yml up -d --build
```

告知用户回滚原因和错误日志。
