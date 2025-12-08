# 网络和端口配置

## 📊 端口分配总览

| 服务 | 端口 | 状态 | 说明 |
|------|------|------|------|
| **comfyui** | 8188 | 可用 | 原始 ComfyUI 容器 |
| **comfyui-nightly** | 8189 | ✅ 运行中 | 使用中的 ComfyUI 容器 |
| **ComfyUI Video Service** | **8096** | ✅ 已配置 | 本项目的 API 服务 |
| 其他服务 | 8001 | ❌ 已占用 | 未知服务 |
| 其他服务 | 3000 | ❌ 已占用 | 未知服务 |
| 其他服务 | 8095 | ❌ 已占用 | 未知服务 |
| marketing streamlit | 8504 | ❌ 已占用 | Streamlit 应用 |

## 🔌 ComfyUI Video Service 网络配置

### 当前配置

```bash
# API 服务
API_HOST=0.0.0.0
API_PORT=8096

# ComfyUI 连接
COMFYUI_URL=http://localhost:8189
COMFYUI_WS_URL=ws://localhost:8189/ws
```

### 访问地址

- **测试界面**: http://localhost:8096/
- **API 文档**: http://localhost:8096/docs
- **健康检查**: http://localhost:8096/health

## 🔗 网络拓扑

```
┌─────────────────────────────────────────────┐
│  Host Machine (localhost)                    │
│                                              │
│  ┌────────────────────┐                     │
│  │  comfyui-nightly   │                     │
│  │  Container         │                     │
│  │  Port: 8188→8189   │◄────┐              │
│  └────────────────────┘     │              │
│          ▲                   │              │
│          │ HTTP/WS           │              │
│          │                   │              │
│  ┌────────────────────┐     │              │
│  │ Video Service      │     │              │
│  │ (Python/FastAPI)   │─────┘              │
│  │ Port: 8096         │                     │
│  └────────────────────┘                     │
│          ▲                                   │
│          │ HTTP                              │
│          │                                   │
│  ┌────────────────────┐                     │
│  │ Web Browser        │                     │
│  │ (Test UI)          │                     │
│  └────────────────────┘                     │
└─────────────────────────────────────────────┘
```

## 🛡️ 防火墙和安全

### 当前开放端口
- 8096: ComfyUI Video Service (对外)
- 8189: ComfyUI (内部连接)

### CORS 配置
```
ALLOWED_ORIGINS=http://localhost:8096,http://localhost:3000,http://localhost:8094
```

## 🔄 Docker 网络

### comfyui-nightly 配置

```yaml
networks:
  comfyui_network:
    driver: bridge
    ipam:
      config:
        - subnet: 192.168.100.0/24
          gateway: 192.168.100.1
```

### 注意事项

1. **ComfyUI 容器网络**: comfyui-nightly 使用自定义网络 `comfyui_network` (192.168.100.0/24)
2. **Video Service**: 当前在主机上运行，通过 localhost:8189 连接到 ComfyUI
3. **后续 Docker 化**: 阶段 6 将把 Video Service 也容器化并加入同一网络

## 🔍 端口冲突排查

### 检查端口占用

```bash
# 检查特定端口
ss -tlnp | grep :8096

# 检查所有相关端口
ss -tlnp | grep -E ':(8096|8189|8001|3000)'

# 列出所有监听端口
netstat -tuln
```

### 查看 Docker 容器端口

```bash
docker ps --format "table {{.Names}}\t{{.Ports}}"
```

### 如果需要更换端口

1. 编辑 `.env` 文件中的 `API_PORT`
2. 编辑 `backend/app/config.py` 中的默认值
3. 重启服务

## 📝 网络连接测试

### 测试 ComfyUI 可达性

```bash
# 测试 HTTP API
curl http://localhost:8189/system_stats

# 测试 WebSocket (需要 websocat 或类似工具)
websocat ws://localhost:8189/ws
```

### 测试 Video Service

```bash
# 健康检查
curl http://localhost:8096/health

# API 文档
curl http://localhost:8096/docs
```

## ⚠️ 已知冲突

| 端口 | 问题 | 解决方案 |
|------|------|----------|
| 8001 | 已被占用 | 改用 8096 |
| 8095 | 已被占用 | 改用 8096 |
| 3000 | 已被占用 | 不使用此端口 |

## 🚀 未来扩展

### 阶段 6: Docker Compose 整合

将使用以下端口：

```yaml
services:
  backend:
    ports:
      - "8096:8096"
  
  celery_worker:
    # 无对外端口
  
  flower:
    ports:
      - "5556:5556"
  
  frontend:
    ports:
      - "4000:4000"
  
  nginx:
    ports:
      - "8094:80"
  
  postgres:
    ports:
      - "5432:5432"
  
  redis:
    ports:
      - "6379:6379"
```

**注意**: 端口 8094 和 5432 可能需要根据实际情况调整。

---

**最后更新**: 2025-11-17
**维护者**: 请在修改网络配置后更新此文档




