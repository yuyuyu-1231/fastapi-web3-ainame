# AI 智能起名助手（FastAPI + uni-app + DeepSeek）

一个前后端分离的 AI 智能取名 Web 应用：用户注册登录后，输入姓氏、性别、字数等要求，即可调用 DeepSeek 大模型生成有出处、有寓意的宝宝名字。

- **后端**：FastAPI + SQLAlchemy 异步 ORM + MySQL + JWT + QQ 邮箱验证码
- **前端**：uni-app（Vue 3 Composition API）+ HBuilderX，一套代码可运行于 H5 / 小程序 / App
- **AI 能力**：LangChain + DeepSeek 大模型，结构化输出（姓名 / 出处 / 寓意）

## ✨ 功能特性

- 📧 邮箱验证码注册（4 位验证码，10 分钟有效期，QQ 邮箱 SMTP 发送）
- 🔐 JWT 双 Token 认证（Access Token / Refresh Token），HTTPBearer 鉴权依赖注入
- 👶 AI 智能起名：姓氏 + 性别 + 字数（单字/两字）+ 自定义要求，输出 5 个候选方案
- 📜 每个名字包含出处（典籍来源）与寓意（字义拆解）
- 🔄 "换一批"功能：自动排除已生成的名字，保证结果不重复
- 🛡️ 密码哈希存储（pwdlib Argon2）、Pydantic 严格参数校验、敏感配置环境变量隔离
- 🗄️ Alembic 数据库版本迁移

## 🛠 技术栈

| 层 | 技术 |
|---|---|
| 后端框架 | FastAPI、Uvicorn |
| ORM / 数据库 | SQLAlchemy 2.x 异步 + aiomysql、MySQL 8.x、Alembic |
| 认证 | PyJWT（HS256）、HTTPBearer |
| 邮件 | fastapi-mail + aiosmtplib（QQ 邮箱 SMTP） |
| AI | LangChain create_agent + langchain-deepseek（structured output） |
| 前端 | uni-app、Vue 3（`<script setup>`） |
| 数据校验 | Pydantic v2（EmailStr、Literal、model_validator） |

## 📁 项目结构

```
├── core/                    # 核心模块
│   ├── agent.py             # DeepSeek 取名 Agent（结构化输出）
│   ├── auth.py              # JWT 签发/校验 + 鉴权依赖
│   └── mail.py              # 邮件实例工厂
├── models/                  # SQLAlchemy 模型（User / EmailCode）
├── repository/              # 数据访问层（用户 / 验证码仓储）
├── routers/                 # 路由层
│   ├── auth_router.py       # 注册 / 登录 / 邮箱验证码
│   └── name_router.py       # AI 起名（需登录）
├── schemas/                 # Pydantic 请求/响应模型
├── settings/                # 配置（从环境变量读取）
├── alembic/                 # 数据库迁移脚本
├── dependencies.py          # FastAPI 依赖注入（session / mail）
├── main.py                  # 应用入口（含 CORS）
└── frontend/                # uni-app 前端
    ├── http/http.js         # 统一请求封装（自动携带 JWT、友好错误提示）
    └── pages/
        ├── register/        # 注册页（验证码 + 倒计时）
        ├── login/           # 登录页（token 存储）
        └── index/           # 起名主页（表单 + 结果 + 换一批）
```

## 🏗 架构设计

```
uni-app 前端
    │  HTTP + Bearer Token（http.js 统一封装）
    ▼
FastAPI 路由层（routers/*）
    │  依赖注入（get_session / get_mail / auth_access_dependency）
    ▼
仓储层（repository/*）──────► SQLAlchemy 异步会话 ──────► MySQL
    │
    ▼
core/agent.py（LangChain Agent）──► DeepSeek 大模型（JSON 结构化输出）
```

- **分层清晰**：路由（HTTP 协议）→ 仓储（数据访问）→ 模型（ORM），各层职责单一
- **依赖注入**：数据库会话、邮件实例、鉴权均通过 FastAPI Depends 注入，便于测试与替换
- **单例设计**：`AuthHandler` 使用线程安全单例元类，避免重复初始化

## 🚀 快速开始

### 环境要求

- Python 3.12+
- MySQL 8.x
- Node.js（可选，仅 H5 调试需要）
- HBuilderX（运行前端）

### 1. 克隆并配置后端

```bash
git clone https://github.com/yuyuyu-1231/fastapi-web3-ainame.git
cd fastapi-web3-ainame

# 创建虚拟环境并安装依赖
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install fastapi uvicorn sqlalchemy aiomysql alembic pydantic pydantic-settings \
            fastapi-mail aiosmtplib pwdlib pyjwt python-dotenv \
            langchain langchain-deepseek
```

### 2. 配置环境变量

```bash
cp .env.example .env
```

编辑 `.env`，填入你自己的配置：

| 变量 | 说明 |
|---|---|
| `DEEPSEEK_API_KEY` | DeepSeek 平台申请的 API Key |
| `DB_URI` | MySQL 连接串（需先建库 `zhiliao_ainame`） |
| `MAIL_USERNAME` / `MAIL_PASSWORD` | QQ 邮箱 + SMTP 授权码（用于发送验证码） |
| `JWT_SECRET_KEY` | JWT 签名密钥 |

### 3. 初始化数据库并启动

```bash
alembic upgrade head          # 执行数据库迁移（创建 user / email_code 表）
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

访问 `http://127.0.0.1:8000/docs` 查看 Swagger 接口文档。

### 4. 运行前端

用 HBuilderX 打开 `frontend/` 目录，菜单「运行」→「运行到浏览器」→ Chrome。
前端请求地址在 `frontend/http/http.js` 中配置（开发环境默认 `http://127.0.0.1:8000`）。

## 📡 API 一览

| 方法 | 路径 | 说明 | 鉴权 |
|---|---|---|---|
| GET | `/auth/code` | 发送邮箱验证码（4 位，10 分钟有效） | 无 |
| POST | `/auth/register` | 注册（邮箱 + 验证码 + 用户名 + 密码） | 无 |
| POST | `/auth/login` | 登录，返回 JWT Access Token | 无 |
| POST | `/name/` | AI 起名（姓氏/性别/字数/要求/排除列表） | Bearer Token |
| GET | `/mail/test` | 邮件发送测试 | 无 |

> 后端默认已开启 CORS，支持 H5 浏览器跨域调试。

## 🔒 安全说明

- `.env` 已被 `.gitignore` 忽略，仓库中仅保留 `.env.example` 模板
- 用户密码使用 Argon2 哈希存储，明文永不落库
- 验证码 10 分钟过期，校验后入库比对
- `/name/` 接口通过 HTTPBearer + JWT 鉴权，未登录返回 403

## 📄 License

仅供学习交流使用。
