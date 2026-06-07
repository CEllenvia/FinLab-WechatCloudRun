# FinLab WeChat Cloud Backend

微信云托管后端，为小程序和电脑上位机提供 REST API 和 WebSocket 实时推送。

## 技术栈

- **框架**: FastAPI
- **ORM**: SQLAlchemy 2.0 (async)
- **数据库**: MySQL (aiomysql)
- **部署**: Docker + 微信云托管

## 本地开发

### 1. 创建虚拟环境

```bash
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 填入数据库和微信配置
```

### 3. 启动 MySQL

```bash
docker run -d --name finlab-mysql \
  -e MYSQL_ROOT_PASSWORD=root \
  -e MYSQL_DATABASE=finlab \
  -p 3306:3306 \
  mysql:8.0
```

### 4. 启动服务

```bash
python -m app.main
# 或
uvicorn app.main:app --reload
```

服务启动后自动建表。访问 http://localhost:8000/docs 查看 Swagger 文档。

## API 端点

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/devices` | 获取设备列表 |
| POST | `/devices/{id}/data` | 设备上报传感器数据 |
| GET | `/alerts?handled=false&limit=50` | 获取告警列表 |
| POST | `/alerts/{id}/ack` | 确认告警 |
| POST | `/alerts/{id}/escalate` | 触发 CALL 兜底 |
| POST | `/wechat/openid` | 微信登录换 openid |
| POST | `/wechat/subscriptions` | 保存订阅授权 |
| POST | `/wechat/subscribe/send` | 发送订阅消息 |
| WS | `/ws/monitor` | 实时监控推送 |
| GET | `/health` | 健康检查 |

## Docker 构建

```bash
docker build -t finlab-backend .
docker run -p 8000:8000 --env-file .env finlab-backend
```

## 微信云托管部署

1. 将代码推送到 Git 仓库
2. 在微信云托管控制台创建服务
3. 关联 Git 仓库，配置环境变量
4. 部署时自动构建 Docker 镜像

## 错误响应格式

```json
{
  "error": {
    "code": "ALERT_NOT_FOUND",
    "message": "alert not found"
  }
}
```
