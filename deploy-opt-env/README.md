# /opt 部署用 .env

在 **VL-ta-gpu-2** 上執行以下指令，把 .env 放到正確位置後再起 docker。

## 1. Engine (.env)

```bash
cp /opt/comfyui/animate_dance/comfyui/comfyui-engine/.env.example /opt/comfyui/animate_dance/comfyui/comfyui-engine/.env
# 或若你從本機複製了 deploy-opt-env 到 server：
cp /path/to/deploy-opt-env/comfyui-engine.env /opt/comfyui/animate_dance/comfyui/comfyui-engine/.env
```

若直接在 server 建立內容：

```bash
cat > /opt/comfyui/animate_dance/comfyui/comfyui-engine/.env << 'EOF'
COMFYUI_DEV_DIR=/opt/comfyui/animate_dance/comfyui_dev
COMFYUI_PROD_DIR=/opt/comfyui/animate_dance/comfyui_prod
EOF
```

## 2. Video Service (.env)

```bash
cp /path/to/deploy-opt-env/comfyui-video-service.env /opt/comfyui/animate_dance/comfyui-video-service/.env
```

或直接寫入：

```bash
cat > /opt/comfyui/animate_dance/comfyui-video-service/.env << 'EOF'
COMFYUI_DATA_DIR=/opt/comfyui/animate_dance/comfyui_dev/ComfyUI
COMFYUI_PROD_DATA_DIR=/opt/comfyui/animate_dance/comfyui_prod/ComfyUI
COMFYUI_PUBLIC_URL=http://YOUR_SERVER_IP:8189
KEYCLOAK_CLIENT_SECRET=<YOUR_KEYCLOAK_CLIENT_SECRET>
EOF
```

（請把 `COMFYUI_PUBLIC_URL` 裡的 host 改成實際 IP 或 hostname。）

## 3. 起 Docker

```bash
# 先起 dev engine (8189)
cd /opt/comfyui/animate_dance/comfyui/comfyui-engine
docker compose up -d comfyui-dev-engine

# 再起 video service (8096)
cd /opt/comfyui/animate_dance/comfyui-video-service
docker compose up -d
```
