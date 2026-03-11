# 部署指南

本文檔詳細說明如何在新環境中部署 ComfyUI Video Generation Platform。

## 📋 目錄

- [系統需求](#系統需求)
- [初次部署](#初次部署)
- [環境配置](#環境配置)
- [啟動服務](#啟動服務)
- [驗證部署](#驗證部署)
- [生產環境部署](#生產環境部署)
- [常見問題](#常見問題)

## 系統需求

### 硬體需求

- **GPU**: NVIDIA GPU (建議 A100 或以上)
- **RAM**: 至少 32GB (建議 64GB)
- **磁碟空間**: 至少 200GB 可用空間
  - ComfyUI 程式: ~5GB
  - Models: ~50-100GB
  - Custom Nodes: ~10GB
  - Outputs: ~50GB+

### 軟體需求

- **作業系統**: Ubuntu 22.04 LTS (建議)
- **Docker**: 20.10+ 
- **Docker Compose**: 2.0+
- **NVIDIA Driver**: 525+ 
- **NVIDIA Container Toolkit**: 已安裝並配置

### 網路需求

- 開放端口: 8096, 8097, 8189, 8190
- 可訪問 Docker Hub 和 PyPI

## 初次部署

### 步驟 1: 安裝 Docker 和 NVIDIA Container Toolkit

```bash
# 安裝 Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# 安裝 NVIDIA Container Toolkit
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | \
  sudo tee /etc/apt/sources.list.d/nvidia-docker.list

sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit
sudo systemctl restart docker

# 驗證 GPU 可用
docker run --rm --gpus all nvidia/cuda:12.4.1-base-ubuntu22.04 nvidia-smi
```

### 步驟 2: Clone 專案

```bash
# Clone 專案
git clone <your-repo-url> comfyui-platform
cd comfyui-platform
```

### 步驟 3: 驗證資料目錄

專案已包含 ComfyUI 程式碼和 custom_nodes，只需確認目錄結構：

```bash
# 檢查目錄結構
ls -la comfyui_dev/
ls -la comfyui_dev/ComfyUI/
ls -la comfyui_dev/custom_nodes/

# 如果目錄不完整，git 應該已經創建了基本結構
```

### 步驟 4: 下載 Models（必須手動下載）

**重要**: Models 檔案因為太大不包含在 git 中，需要手動下載。

```bash
# 進入專案目錄
cd comfyui_dev/ComfyUI/models

# 下載必要的 models（範例）
# 詳細清單請參考 MODELS.md

# Checkpoints
mkdir -p checkpoints
cd checkpoints
# wget <model-url>

# VAE
mkdir -p ../vae
cd ../vae
# wget <vae-url>

# ControlNet
mkdir -p ../controlnet
cd ../controlnet
# wget <controlnet-url>

# 其他 models 目錄
cd ../../..
mkdir -p models
cd models
# 下載額外的 models
```

**注意**: 詳細的 models 清單和下載連結請參考 `MODELS.md` 文檔。

### 步驟 5: 驗證 Custom Nodes

Custom nodes 已包含在 git 中，確認是否完整：

```bash
cd comfyui_dev/custom_nodes
ls -la

# 應該看到以下目錄（範例）：
# - ComfyUI-Manager
# - ComfyUI-AnimateDiff-Evolved
# - ComfyUI-WanVideoWrapper
# - SteadyDancer
# ... 等
```

如果有缺少的 custom nodes，請參考 `MODELS.md` 中的清單補充安裝。

## 環境配置

### ComfyUI Engine 配置

```bash
cd comfyui/comfyui-engine
cp .env.example .env
nano .env
```

編輯 `.env`:
```bash
# 設定你的實際路徑（必須使用絕對路徑）
# 範例：如果專案 clone 到 /opt/comfyui/animate_dance
COMFYUI_PROD_DIR=/opt/comfyui/animate_dance/comfyui_prod
COMFYUI_DEV_DIR=/opt/comfyui/animate_dance/comfyui_dev
```

### Video Service 配置

```bash
cd comfyui-video-service
cp .env.example .env
nano .env
```

編輯 `.env`:
```bash
# Dev 環境（必須使用絕對路徑）
# 範例：如果專案 clone 到 /opt/comfyui/animate_dance
COMFYUI_DATA_DIR=/opt/comfyui/animate_dance/comfyui_dev/ComfyUI

# Prod 環境（用於 docker-compose.prod.yml）
COMFYUI_PROD_DATA_DIR=/opt/comfyui/animate_dance/comfyui_prod/ComfyUI

# 設定你的伺服器 IP
# ⚠ Dev 用 8189，Prod 用 8190
COMFYUI_PUBLIC_URL=http://YOUR_SERVER_IP:8189

# Keycloak Secret（從 Keycloak Admin Console 獲取）
KEYCLOAK_CLIENT_SECRET=<YOUR_KEYCLOAK_CLIENT_SECRET>
```

## 啟動服務

### 新機器或缺少 Keycloak/PostgreSQL 時：先啟動 Infra

若為全新環境或尚未有 `ovi-keycloak`、`ovi-postgres`，需先啟動共用基礎服務（Keycloak + PostgreSQL），再啟動 Engine 與 Video Service。

```bash
# 在專案根目錄執行
cd /path/to/comfyui-platform

# 1. 建立 Docker network（若尚未存在）
docker network create comfyui_data_comfyui_network

# 2. 啟動 Infra（Keycloak + PostgreSQL）
docker compose -f docker-compose.infra.yml up -d

# 3. 確認服務正常
docker ps
# 應看到 ovi-postgres (port 5433)、ovi-keycloak (port 8084)
```

資料會寫入 `infra/postgres_data`、`infra/keycloak_data`（首次執行時自動建立，已列入 .gitignore）。  
之後照下方「開發環境」或「生產環境」步驟啟動 Engine 與 Video Service 即可。

### 開發環境

```bash
# 1. 啟動 Dev Engine
cd comfyui/comfyui-engine
docker compose up -d comfyui-dev-engine

# 等待 engine 完全啟動（約 1-2 分鐘）
docker logs -f comfyui-dev-engine

# 2. 啟動 Dev Service
cd ../../comfyui-video-service
docker compose up -d

# 檢查狀態
docker ps
```

### 生產環境

```bash
# 1. 啟動 Prod Engine
cd comfyui/comfyui-engine
docker compose up -d comfyui-prod-engine

# 2. 啟動 Prod Service
cd ../../comfyui-video-service
docker compose -f docker-compose.prod.yml up -d

# 檢查狀態
docker ps
```

### 同時啟動 Dev 和 Prod

```bash
# 啟動所有 Engines
cd comfyui/comfyui-engine
docker compose up -d

# 啟動所有 Services
cd ../../comfyui-video-service
docker compose up -d
docker compose -f docker-compose.prod.yml up -d
```

## 驗證部署

### 1. 檢查 Container 狀態

```bash
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
```

應該看到：
- `comfyui-dev-engine` (Up)
- `comfyui-prod-engine` (Up)
- `comfyui-video-service-dev` (Up)
- `comfyui-video-service-prod` (Up)

### 2. 檢查 ComfyUI Engine

```bash
# Dev Engine
curl http://localhost:8189

# Prod Engine
curl http://localhost:8190
```

### 3. 檢查 Video Service

```bash
# Dev Service
curl http://localhost:8096/health

# Prod Service
curl http://localhost:8097/health
```

### 4. 檢查 Custom Nodes 載入

```bash
# 查看 Dev Engine 日誌
docker logs comfyui-dev-engine 2>&1 | grep "Import times"

# 查看 Prod Engine 日誌
docker logs comfyui-prod-engine 2>&1 | grep "Import times"
```

### 5. 測試影片生成

訪問 `http://YOUR_IP:8096` 或 `http://YOUR_IP:8097`，上傳圖片和影片進行測試。

## 生產環境部署

### 安全性設定

1. **修改預設密碼**
```bash
# 在 docker-compose.prod.yml 中修改 database 密碼
DATABASE_URL=postgresql://ovi_user:STRONG_PASSWORD@ovi-postgres:5432/ovi_db
```

2. **設定防火牆**
```bash
# 只開放必要的端口
sudo ufw allow 8097/tcp  # Prod Service
sudo ufw allow 8190/tcp  # Prod Engine (如需外部訪問)
sudo ufw enable
```

3. **使用 HTTPS**
建議在前端加上 Nginx 反向代理並配置 SSL 證書。

### 效能優化

1. **調整 Docker 資源限制**
```yaml
# 在 docker-compose.yml 中
deploy:
  resources:
    limits:
      memory: 32G
    reservations:
      memory: 16G
```

2. **啟用 GPU 記憶體優化**
```bash
# 在 ComfyUI 啟動參數中
CLI_ARGS=--listen 0.0.0.0 --lowvram
```

### 監控與日誌

1. **設定日誌輪轉**
```bash
# 在 docker-compose.yml 中
logging:
  driver: "json-file"
  options:
    max-size: "10m"
    max-file: "3"
```

2. **監控 Container 健康狀態**
```bash
# 定期檢查
docker ps --filter "status=exited"
docker stats
```

### 備份策略

1. **定期備份資料**
```bash
#!/bin/bash
# backup.sh — 在專案根目錄執行

BACKUP_DIR="/backup/comfyui_$(date +%Y%m%d)"
mkdir -p $BACKUP_DIR

# 備份 custom nodes
rsync -av comfyui_prod/custom_nodes/ $BACKUP_DIR/custom_nodes/

# 備份 workflows
rsync -av comfyui_prod/ComfyUI/user/ $BACKUP_DIR/user/

# 備份環境變數（注意安全性）
cp comfyui-video-service/.env $BACKUP_DIR/.env.backup
```

2. **設定 Cron Job**
```bash
# 每天凌晨 2 點備份
0 2 * * * /path/to/backup.sh
```

## 常見問題

### Q: Container 啟動後立即退出？

**A**: 檢查日誌找出原因
```bash
docker logs <container-name>
```

常見原因：
- 環境變數路徑錯誤
- 資料目錄不存在
- 權限問題

### Q: 前端顯示 `Loading aborted due to error reloading workflow data`？

**A**: 這通常是因為 `.local/` 目錄缺失，導致容器使用了 Docker image 內的新版前端。
新版前端與缺少 `comfyui-workflow-templates` 不相容。

解決方式：確認 git pull 後 `comfyui_dev/.local/` 和 `comfyui_prod/.local/` 目錄存在。
```bash
ls comfyui_dev/.local/lib/python3.12/site-packages/comfyui_frontend_package/
```

### Q: Custom Nodes 載入失敗？

**A**: 
1. 檢查 Python 依賴是否安裝
2. 查看 Dockerfile 是否包含必要的套件
3. 重建 Docker image

```bash
cd comfyui/comfyui-engine
docker compose build --no-cache
docker compose up -d
```

### Q: GPU 無法使用？

**A**: 
1. 確認 NVIDIA Driver 已安裝
2. 確認 NVIDIA Container Toolkit 已安裝
3. 測試 GPU 可用性

```bash
docker run --rm --gpus all nvidia/cuda:12.4.1-base-ubuntu22.04 nvidia-smi
```

### Q: Models 找不到？

**A**: 
1. 確認 models 已下載到正確目錄
2. 檢查目錄結構是否正確
3. 重啟 ComfyUI engine

### Q: Dev 和 Prod 環境任務混淆？

**A**: 
確認環境變數設定正確：
- Dev Service → `COMFYUI_URL=http://comfyui-dev:8188`
- Prod Service → `COMFYUI_URL=http://comfyui-prod:8188`

重新創建 container:
```bash
docker compose up -d --force-recreate
```

### Q: 磁碟空間不足？

**A**: 
1. 清理舊的 outputs
2. 清理 Docker images 和 containers
```bash
docker system prune -a
```
3. 考慮使用外部儲存掛載 models 目錄

## 更新與維護

### 更新 ComfyUI

```bash
# 在專案根目錄執行
cd comfyui_dev/ComfyUI
git pull

cd ../../comfyui_prod/ComfyUI
git pull

# 重啟 engines
cd ../../comfyui/comfyui-engine
docker compose restart
```

### 更新 Custom Nodes

```bash
# 在專案根目錄執行
cd comfyui_dev/custom_nodes/<node-name>
git pull

# 如有新依賴，更新 Dockerfile 並重建
cd ../../comfyui/comfyui-engine
docker compose build
docker compose up -d
```

### 更新 Video Service

```bash
git pull
docker compose build
docker compose up -d
```

## 遷移到其他伺服器

### 1. 備份資料

```bash
# 在舊伺服器上
tar -czf comfyui_backup.tar.gz \
  /data/comfyui_dev/custom_nodes \
  /data/comfyui_dev/ComfyUI/user \
  /data/comfyui_prod/custom_nodes \
  /data/comfyui_prod/ComfyUI/user
```

### 2. 複製 Models（可選）

如果網路允許，可以直接複製 models 目錄，否則在新伺服器重新下載。

### 3. 在新伺服器上部署

按照「初次部署」步驟進行，然後還原備份的資料。

### 4. 還原資料

```bash
# 解壓備份
tar -xzf comfyui_backup.tar.gz -C /

# 還原環境變數
cp backup/.env.backup comfyui-video-service/.env
# 記得修改 IP 和路徑
```

## 支援與協助

如遇到問題，請：
1. 查看相關 container 的日誌
2. 檢查環境變數設定
3. 參考本文檔的「常見問題」章節
4. 查看主 README.md 和各子專案的 README

---

**最後更新**: 2026-02-26
