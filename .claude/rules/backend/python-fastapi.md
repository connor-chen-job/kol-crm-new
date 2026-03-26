---
paths:
  - "kol-crm-new/backend/**/*.py"
---

# 后端 Python/FastAPI 编码规范

## 异步优先
- 所有端点函数使用 `async def`
- 数据库操作使用 `AsyncSession`，不使用同步 session
- 外部 HTTP 调用使用 `httpx.AsyncClient`，不使用 requests
- 文件 I/O 使用 `aiofiles` 或在线程池中执行

## 分层架构
- **API 层** (`api/`): 路由定义、参数校验、调用 service、返回响应。不包含业务逻辑
- **Service 层** (`services/`): 业务逻辑。接收 `AsyncSession` 参数，返回 model 或 schema 对象
- **Model 层** (`models/`): SQLAlchemy ORM 定义。关系用 `relationship()`，外键用 `ForeignKey`
- **Schema 层** (`schemas/`): Pydantic v2 模型。请求/响应分开定义 (XxxCreate, XxxUpdate, XxxResponse)

## 认证 & 权限
- 所有新端点必须添加认证依赖 `Depends(get_current_user)`
- 需要特定角色时使用 `Depends(require_role("admin", "regional_manager"))`
- 非 admin 用户的数据查询必须调用 `region_filter()` 进行区域过滤
- 敏感操作（删除、用户管理）限制为 admin 角色

## 数据库
- 主键使用 UUID (`uuid.uuid4`)
- 时间字段使用 `DateTime(timezone=True)`，默认 `func.now()`
- JSONB 字段用于灵活数据 (contact_info, pricing, extra)
- 枚举类型使用 Python `enum.Enum` + SQLAlchemy `Enum`

## 错误处理
- 业务异常使用 `HTTPException` 抛出，附带正确的 status_code
- 404: 资源不存在, 401: 未认证, 403: 无权限, 409: 冲突, 422: 参数校验失败
- 不要捕获通用 `Exception` 后静默处理

## API 设计
- 路由前缀 `/api/v1`
- 列表接口支持分页 (limit/offset)
- 新路由在 `api/router.py` 中注册
- 响应模型使用 `response_model` 参数声明
