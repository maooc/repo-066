# 员工离职交接与权限回收系统 (MVP)

基于 FastAPI + SQLAlchemy + PostgreSQL 的员工离职交接与权限回收系统后端。

## 技术栈

- **Python 3.11+**
- **FastAPI** - Web 框架
- **SQLAlchemy 2.0** - ORM
- **PostgreSQL 15** - 数据库
- **Alembic** - 数据库迁移
- **JWT** - 身份认证

## 快速开始

### 使用 Docker (推荐)

```bash
# 1. 构建 Docker 镜像
docker build -t offboarding-system .

# 2. 运行容器 (使用宿主机端口 18066)
docker run -d -p 18066:8000 --name docker-question-066 offboarding-system

# 3. 等待服务启动 (约 10 秒)，然后访问
# API 文档: http://127.0.0.1:18066/docs
# Swagger UI: http://127.0.0.1:18066/redoc
```

## 测试账号

| 用户名 | 密码 | 角色 | 说明 |
|--------|------|------|------|
| `hr_admin` | `hr123456` | HR | HR 管理员 |
| `dept_manager` | `manager123` | manager | 部门主管 |
| `it_admin` | `it123456` | admin_it | IT 管理员 |
| `office_admin` | `office123` | admin_office | 行政管理员 |
| `auditor` | `audit123` | auditor | 审计员 |

**测试员工 (用于发起离职):**

| 员工ID | 姓名 | 部门 |
|--------|------|------|
| `EMP201` | 张三 | 技术部 |
| `EMP202` | 李四 | 市场部 |
| `EMP203` | 王五 | 财务部 |

## API 接口列表

### 认证接口

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| POST | `/api/v1/auth/login` | 登录获取 Token | 公开 |
| GET | `/api/v1/auth/me` | 获取当前用户信息 | 已认证 |

### 员工接口

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| GET | `/api/v1/employees/` | 员工列表 | HR/Manager/Auditor |
| GET | `/api/v1/employees/{id}` | 员工详情 | HR/Manager/Auditor |

### 离职申请接口

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| POST | `/api/v1/offboardings/` | 发起离职申请 | HR |
| GET | `/api/v1/offboardings/` | 离职申请列表 | HR/Auditor |
| GET | `/api/v1/offboardings/{id}` | 离职申请详情 | 所有角色 |
| POST | `/api/v1/offboardings/{id}/close` | HR 结案 | HR |
| POST | `/api/v1/offboardings/{id}/cancel` | 撤销离职申请 | HR |

### 交接任务接口

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| GET | `/api/v1/tasks/my` | 我的交接任务 | Manager/IT/Office |
| POST | `/api/v1/tasks/{id}/complete` | 完成交接任务 | Manager/IT/Office |

### 日志接口

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| GET | `/api/v1/mock-provider-logs` | Mock 回收日志 | HR/Auditor |
| GET | `/api/v1/audit-logs` | 审计日志 | Auditor/HR |

## 验收步骤示例

### 步骤 1: HR 登录并获取 Token

```bash
curl -X POST "http://127.0.0.1:18066/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=hr_admin&password=hr123456"
```

### 步骤 2: HR 查看员工列表

```bash
curl "http://127.0.0.1:18066/api/v1/employees/" \
  -H "Authorization: Bearer <HR_TOKEN>"
```

### 步骤 3: HR 为员工发起离职

```bash
curl -X POST "http://127.0.0.1:18066/api/v1/offboardings/" \
  -H "Authorization: Bearer <HR_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "employee_id": 1,
    "last_workday": "2026-05-15T18:00:00",
    "reason": "个人原因辞职"
  }'
```

## 命令参考

```bash
# 查看容器日志
docker logs docker-question-066

# 进入容器
docker exec -it docker-question-066 bash

# 停止容器
docker stop docker-question-066

# 移除容器
docker rm docker-question-066
```