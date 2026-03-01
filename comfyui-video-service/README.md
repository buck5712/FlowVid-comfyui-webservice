# ComfyUI Video Service

FastAPI 後端服務，提供 AI 影片生成 API，支援 Animate Dance 和 Human Dance 兩種影片生成模式。

## 📋 目錄結構

```
comfyui-video-service/
├── backend/                    # FastAPI 後端
│   ├── app/
│   │   ├── main_simple.py     # 主要 API 入口
│   │   ├── config.py          # 配置設定
│   │   └── auth.py            # Keycloak 認證
│   ├── services/
│   │   └── comfyui_client.py  # ComfyUI API 客戶端
│   └── models/                # 資料模型
├── frontend/                   # 前端 UI
│   ├── index.html             # 主頁面
│   └── static/                # 靜態資源
├── workflow-templates/         # ComfyUI Workflow 模板
│   ├── wan-animate.json       # Animate Dance workflow
│   ├── SteadyDancer.json      # Human Dance workflow
│   └── default_prompts.json   # 預設 prompts
├── docker-compose.yml          # Dev 環境配置
├── docker-compose.prod.yml     # Prod 環境配置
├── Dockerfile                  # Docker 映像檔
├── .env.example                # 環境變數範例
└── README.md                   # 本文件
```

## 🏗️ 架構說明

### Dev 環境 (Port 8096)
- 連接到 Dev Engine (`comfyui-dev:8188`)
- 掛載程式碼目錄，支援即時更新
- 使用 `comfyui_dev` 的 input/output 目錄

### Prod 環境 (Port 8097)
- 連接到 Prod Engine (`comfyui-test:8188`)
- 不掛載程式碼，使用 Docker image 內的程式碼
- 使用 `comfyui_prod` 的 input/output 目錄

## 🚀 快速開始

### 1. 環境設定

```bash
# 複製環境變數範例
cp .env.example .env

# 編輯環境變數
nano .env
```

**必須設定的環境變數**：
```bash
# Dev 環境
COMFYUI_DATA_DIR=/path/to/your/comfyui_dev/ComfyUI

# Prod 環境
COMFYUI_PROD_DATA_DIR=/path/to/your/comfyui_prod/ComfyUI

# ComfyUI 外部訪問 URL
COMFYUI_PUBLIC_URL=http://YOUR_SERVER_IP:8190

# Keycloak Secret
KEYCLOAK_CLIENT_SECRET=your_secret_here
```

### 2. 啟動 Dev 環境

```bash
# 確保 Dev Engine 已啟動
cd ../comfyui/comfyui-engine
docker compose up -d comfyui-dev-engine

# 啟動 Dev Service
cd ../../comfyui-video-service
docker compose up -d
```

訪問：http://YOUR_IP:8096

### 3. 啟動 Prod 環境

```bash
# 確保 Prod Engine 已啟動
cd ../comfyui/comfyui-engine
docker compose up -d comfyui-prod-engine

# 啟動 Prod Service
cd ../../comfyui-video-service
docker compose -f docker-compose.prod.yml up -d
```

訪問：http://YOUR_IP:8097

## 🎯 功能特性

### Animate Dance
將靜態圖片轉換為跳舞影片

**特點**：
- 支援自訂舞蹈動作參考影片
- 建議圖片尺寸：480 × 832 (9:16 ratio)
- 提供線上裁切工具連結
- 支援多種參數調整（steps, cfg_scale, seed 等）

**API Endpoint**: `POST /api/v1/generate`

### Human Dance (SteadyDancer)
生成穩定的人物跳舞影片

**特點**：
- 更穩定的人物動作
- 建議圖片尺寸：720 × 1280 (9:16 ratio)
- 提供線上裁切工具連結
- 支援 pose strength 調整

**API Endpoint**: `POST /api/generate`

### 其他功能
- **任務狀態查詢**: `GET /api/v1/status/{task_id}`
- **任務歷史**: `GET /api/v1/tasks`
- **隊列狀態**: `GET /api/v1/queue`
- **WebSocket 即時進度**: 支援即時監控任務進度

## 🔧 開發指南

### 修改 Workflow

Workflow 模板位於 `workflow-templates/` 目錄：

1. 編輯對應的 JSON 檔案
2. 重啟 service container
3. 測試新的 workflow

### 新增 API Endpoint

1. 在 `backend/app/main_simple.py` 新增路由
2. 實作業務邏輯
3. 更新前端 UI（如需要）
4. 測試並部署

### 本地開發（不使用 Docker）

```bash
# 安裝依賴
cd backend
pip install -r requirements.txt

# 設定環境變數
export COMFYUI_URL=http://localhost:8188
export COMFYUI_PUBLIC_URL=http://localhost:8188
# ... 其他環境變數

# 啟動開發伺服器
uvicorn app.main_simple:app --reload --host 0.0.0.0 --port 8096
```

## 📦 Workflow Templates

### wan-animate.json
Animate Dance 的 workflow 模板

**主要節點**：
- WanVideoSetLoRAs: 設定 LoRA 權重
- WanVideoSampler: 影片生成採樣器
- VAEDecode: VAE 解碼

### SteadyDancer.json
Human Dance 的 workflow 模板

**主要節點**：
- SteadyDancerPoseEncoder: Pose 編碼
- WanVideoSampler: 影片生成
- 支援 pose strength 調整

### 自訂 Workflow

1. 在 ComfyUI UI 中設計 workflow
2. 匯出為 JSON
3. 將動態參數改為變數（如 `{{prompt}}`, `{{image_path}}`）
4. 放入 `workflow-templates/` 目錄
5. 在後端程式碼中載入並使用

## 🔐 認證與授權

使用 Keycloak 進行使用者認證：

- **Realm**: ovi-realm
- **Client ID**: ovi-backend
- **認證方式**: Bearer Token

前端會自動處理 token 刷新和認證流程。

## 🌐 API 文檔

啟動服務後訪問：
- Swagger UI: http://YOUR_IP:8096/docs
- ReDoc: http://YOUR_IP:8096/redoc

## 📊 監控與日誌

### 查看日誌

```bash
# Dev Service
docker logs -f comfyui-video-service-dev

# Prod Service
docker logs -f comfyui-video-service-prod
```

### 健康檢查

```bash
# 檢查服務狀態
curl http://localhost:8096/health

# 檢查 ComfyUI 連接
curl http://localhost:8096/api/v1/queue
```

## 🔄 更新與部署

### 更新程式碼

```bash
# 拉取最新程式碼
git pull

# 重建並重啟 Dev 環境
docker compose build
docker compose up -d

# 重建並重啟 Prod 環境
docker compose -f docker-compose.prod.yml build
docker compose -f docker-compose.prod.yml up -d
```

### 資料庫遷移

```bash
# 進入 container
docker exec -it comfyui-video-service-dev bash

# 執行遷移
alembic upgrade head
```

## ⚠️ 注意事項

1. **環境變數**: `.env` 檔案包含敏感資訊，不要提交到 git
2. **ComfyUI 連接**: 確保連接到正確的 ComfyUI Engine
   - Dev: `comfyui-dev:8188`
   - Prod: `comfyui-test:8188`
3. **檔案路徑**: 確保 `COMFYUI_DATA_DIR` 路徑正確
4. **Network**: 確保在正確的 Docker network (`comfyui_data_comfyui_network`)

## 🐛 常見問題

### Q: 無法連接到 ComfyUI？
A: 
1. 檢查 ComfyUI Engine 是否啟動
2. 確認 network alias 設定正確
3. 查看 `COMFYUI_URL` 環境變數

### Q: 任務提交後沒有回應？
A: 
1. 檢查 ComfyUI Engine 日誌
2. 確認 workflow JSON 格式正確
3. 檢查 models 是否已下載

### Q: 前端無法訪問？
A: 
1. 確認 container 已啟動
2. 檢查防火牆設定
3. 確認 port mapping 正確

### Q: Keycloak 認證失敗？
A: 
1. 檢查 `KEYCLOAK_CLIENT_SECRET` 是否正確
2. 確認 Keycloak 服務已啟動
3. 檢查 token 是否過期

## 📚 相關文檔

- [主專案 README](../README.md)
- [ComfyUI Engine README](../comfyui/comfyui-engine/README.md)
- [部署指南](../DEPLOYMENT.md)
- [FastAPI 官方文檔](https://fastapi.tiangolo.com/)
- [Keycloak 文檔](https://www.keycloak.org/documentation)

## 🤝 貢獻

歡迎提交 Issue 和 Pull Request。

## 📝 授權

請根據專案需求添加授權資訊。
