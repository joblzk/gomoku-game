# 电商网站项目计划

## 项目概述

基于 Python + FastAPI 构建的轻量电商网站，支持商品浏览、购物车、订单管理和用户认证。

---

## 技术方案

| 层次 | 技术选型 | 说明 |
|------|----------|------|
| Web 框架 | FastAPI | 高性能异步框架，自带 OpenAPI 文档 |
| ORM | SQLAlchemy 2.x | 异步 ORM，支持多数据库 |
| 数据库 | SQLite（开发）/ PostgreSQL（生产） | 轻量易启动 |
| 认证 | JWT（python-jose） | 无状态 Token 认证 |
| 密码加密 | passlib[bcrypt] | 行业标准密码哈希 |
| 数据校验 | Pydantic v2 | FastAPI 内置集成 |
| 前端模板 | Jinja2 + 原生 CSS | 无需 Node.js，SSR 渲染 |
| 依赖管理 | pip + requirements.txt | 简洁直接 |

---

## 功能模块

### Phase 1 — 基础骨架
- [ ] 项目结构初始化
- [ ] 数据库模型定义（User、Product、Order、OrderItem、Cart）
- [ ] 数据库连接与迁移（Alembic）
- [ ] 配置管理（config.py，支持 .env）

### Phase 2 — 用户认证
- [ ] 用户注册 `/api/auth/register`
- [ ] 用户登录 `/api/auth/login`（返回 JWT）
- [ ] 受保护路由依赖注入 `get_current_user`
- [ ] 登出（客户端清 Token）

### Phase 3 — 商品模块
- [ ] 商品列表 `GET /api/products`（分页、分类筛选）
- [ ] 商品详情 `GET /api/products/{id}`
- [ ] 商品创建/更新/删除（管理员权限）
- [ ] 商品图片字段支持 URL

### Phase 4 — 购物车
- [ ] 查看购物车 `GET /api/cart`
- [ ] 加入购物车 `POST /api/cart/items`
- [ ] 修改数量 `PUT /api/cart/items/{id}`
- [ ] 删除条目 `DELETE /api/cart/items/{id}`

### Phase 5 — 订单模块
- [ ] 从购物车结算创建订单 `POST /api/orders`
- [ ] 订单列表 `GET /api/orders`
- [ ] 订单详情 `GET /api/orders/{id}`
- [ ] 订单状态流转（pending → paid → shipped → delivered）

### Phase 6 — 前端页面（Jinja2）
- [ ] 首页（商品列表）
- [ ] 商品详情页
- [ ] 购物车页
- [ ] 登录/注册页
- [ ] 我的订单页

---

## 项目目录结构

```
shop-demo/
├── app/
│   ├── __init__.py
│   ├── main.py             # FastAPI 应用入口
│   ├── config.py           # 配置（读取 .env）
│   ├── database.py         # 数据库连接与 Session
│   ├── models/             # SQLAlchemy 模型
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── product.py
│   │   ├── cart.py
│   │   └── order.py
│   ├── schemas/            # Pydantic 请求/响应模型
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── product.py
│   │   ├── cart.py
│   │   └── order.py
│   ├── routers/            # 路由层
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── products.py
│   │   ├── cart.py
│   │   └── orders.py
│   ├── services/           # 业务逻辑层
│   │   ├── __init__.py
│   │   ├── auth_service.py
│   │   ├── product_service.py
│   │   ├── cart_service.py
│   │   └── order_service.py
│   ├── dependencies.py     # 共享依赖（get_db, get_current_user）
│   └── templates/          # Jinja2 HTML 模板
│       ├── base.html
│       ├── index.html
│       ├── product_detail.html
│       ├── cart.html
│       ├── login.html
│       └── orders.html
├── alembic/                # 数据库迁移
├── tests/                  # 测试
│   ├── test_auth.py
│   ├── test_products.py
│   └── test_orders.py
├── .env.example
├── alembic.ini
├── requirements.txt
└── CLAUDE.md
```

---

## API 端点汇总

```
POST   /api/auth/register
POST   /api/auth/login

GET    /api/products
POST   /api/products
GET    /api/products/{id}
PUT    /api/products/{id}
DELETE /api/products/{id}

GET    /api/cart
POST   /api/cart/items
PUT    /api/cart/items/{item_id}
DELETE /api/cart/items/{item_id}

POST   /api/orders
GET    /api/orders
GET    /api/orders/{id}
PUT    /api/orders/{id}/status

GET    /
GET    /products/{id}
GET    /cart
GET    /login
GET    /register
GET    /orders
```

---

## 实施顺序

1. `requirements.txt` + `.env.example`
2. `app/config.py` + `app/database.py`
3. `app/models/` — 全部 SQLAlchemy 模型
4. `app/schemas/` — 全部 Pydantic schema
5. `app/dependencies.py`
6. `app/services/` — 业务逻辑
7. `app/routers/` — 路由
8. `app/main.py` — 装配
9. `app/templates/` — 前端页面
10. `tests/` — 单元测试
