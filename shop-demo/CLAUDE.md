# Python 项目代码生成规范

本文件为 Claude Code 在生成和修改本项目代码时必须遵守的规范。

---

## 1. 语言与格式

- 使用 **Python 3.11+** 语法，充分利用 `match`、`TypeAlias`、`Self` 等新特性。
- 全部代码遵循 **PEP 8**；行宽限制 **100** 字符。
- 使用 **双引号** 作为字符串定界符（与 Black 默认保持一致）。
- 所有公开函数、类、方法必须有 **类型注解**（参数 + 返回值）。
- 禁止使用裸 `except:`，必须指定具体异常类型。

## 2. 项目结构约定

```
app/
  models/     # 纯 SQLAlchemy ORM 定义，不含业务逻辑
  schemas/    # 纯 Pydantic 输入/输出模型，不含 DB 操作
  routers/    # 路由层：仅做参数校验和调用 service，不含业务逻辑
  services/   # 业务逻辑层：所有数据库读写在此完成
  dependencies.py  # 共享 FastAPI Depends
```

- **严禁在 router 中直接操作数据库**，必须经过 service 层。
- **严禁在 model 中编写业务逻辑**，model 只定义字段与关系。

## 3. FastAPI 规范

- 每个路由函数必须标注完整的 `response_model`。
- 路由函数命名使用动词前缀：`get_`, `create_`, `update_`, `delete_`。
- 使用 `APIRouter` 分模块注册，统一在 `main.py` 中 `include_router`。
- 所有错误响应使用 `HTTPException`，状态码语义必须正确（400/401/403/404/422/500）。
- 分页参数统一命名：`skip: int = 0, limit: int = 20`。

## 4. SQLAlchemy 规范

- 使用 **SQLAlchemy 2.x 风格**（`select()` 而非 `session.query()`）。
- 模型基类继承 `Base = DeclarativeBase()`。
- 每张表必须有 `id`（Integer 主键，自增）、`created_at`、`updated_at` 字段。
- 关系字段使用 `relationship(..., back_populates=...)`，双向声明。
- 数据库操作全部使用 **同步 Session**（`SessionLocal`），通过 `Depends(get_db)` 注入。

## 5. Pydantic 规范

- 使用 **Pydantic v2** 语法（`model_config = ConfigDict(...)`，而非 `class Config`）。
- Request schema 命名：`{Entity}Create`、`{Entity}Update`。
- Response schema 命名：`{Entity}Response`，启用 `from_attributes = True`。
- 敏感字段（密码）永远不出现在 Response schema 中。
- 金额字段使用 `Decimal`，不使用 `float`。

## 6. 认证与安全

- 密码存储必须使用 `passlib[bcrypt]` 哈希，**禁止明文存储**。
- JWT 密钥从环境变量 `SECRET_KEY` 读取，**禁止硬编码**。
- 所有需要登录的路由必须注入 `current_user: User = Depends(get_current_user)`。
- 管理员操作额外注入 `Depends(require_admin)`。
- 用户只能操作自己的资源（购物车、订单），service 层必须校验 `owner_id == current_user.id`。

## 7. 配置管理

- 所有配置通过 `app/config.py` 中的 `Settings`（继承 `pydantic_settings.BaseSettings`）读取。
- 敏感配置（`SECRET_KEY`、`DATABASE_URL`）只从 `.env` 文件或环境变量读取。
- 不在代码中写死任何 URL、密钥或密码。

## 8. 错误处理

- service 层抛出具体异常（如 `ProductNotFoundError`），router 层统一捕获并转为 `HTTPException`。
- 不向前端泄露内部错误堆栈；500 错误只返回通用消息。
- 数据库操作失败时必须回滚 Session。

## 9. 测试规范

- 测试文件放在 `tests/` 目录，命名 `test_{module}.py`。
- 使用 `pytest` + `httpx.AsyncClient` 进行 API 集成测试。
- 测试数据库使用独立的 SQLite in-memory 实例，不污染开发数据库。
- 每个 API 端点至少覆盖：正常路径、缺少认证、资源不存在三种场景。

## 10. 注释规范

- **默认不写注释**。仅在以下情况添加单行注释：
  - 非显而易见的业务约束（如"库存为 0 时仍允许加入购物车但下单时校验"）
  - 绕过框架默认行为的特殊处理
  - 第三方库的非直觉用法
- 禁止写"这个函数做了什么"类的描述性注释，用好函数名代替。

## 11. 代码生成时的额外要求

- 生成新文件前先确认文件是否已存在，避免覆盖已有代码。
- 每次只实现 plan.md 中当前阶段的任务，不超前实现。
- 生成的每个文件必须是**完整可运行**的，不留 `# TODO` 占位符。
- 依赖版本必须在 `requirements.txt` 中**精确锁定**（使用 `==`）。
