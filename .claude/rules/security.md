---
paths:
  - "kol-crm-new/**/*.py"
  - "kol-crm-new/**/*.ts"
  - "kol-crm-new/**/*.vue"
---

# 安全规范

## 认证 & 授权
- 所有新 API 端点必须有认证（除 /auth/login 和 /auth/refresh）
- 数据操作端点必须有角色授权检查
- 非 admin 用户的数据访问必须经过 region_filter 区域过滤
- JWT SECRET_KEY 必须使用 `openssl rand -hex 32` 生成，禁止硬编码

## 输入校验
- 后端: 所有输入通过 Pydantic schema 校验
- 前端: 表单提交前使用 Element Plus 验证规则
- SQL: 使用 SQLAlchemy ORM/参数化查询，禁止字符串拼接 SQL
- 文件路径: 禁止用户输入直接拼接文件路径

## 敏感信息
- 禁止在代码中硬编码密码、API Key、Token
- 所有密钥通过环境变量注入
- .env 文件不提交到 git（已在 .gitignore）
- 日志中不输出密码、token 等敏感字段
- 响应中不返回 hashed_password

## 安全头 (已配置)
- X-Frame-Options: DENY
- X-Content-Type-Options: nosniff
- X-XSS-Protection: 1; mode=block
- Strict-Transport-Security (生产环境 via Caddy)

## 速率限制
- 登录接口: 10 次/5 分钟/IP (via Redis)
- 如新增公开接口需评估是否添加限流

## CORS
- 开发环境: 允许 localhost 来源
- 生产环境: 仅允许 DOMAIN 配置的域名
