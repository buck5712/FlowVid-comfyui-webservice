# ComfyUI Video Generation Platform

AI 影片生成平台，基於 ComfyUI 引擎，提供 Animate Dance 和 Human Dance 兩種影片生成服務。

## 📁 專案結構

```
.
├── comfyui/
│   └── comfyui-engine/          # ComfyUI 引擎 Docker 環境
│       ├── Dockerfile           # Production Dockerfile
│       ├── Dockerfile.dev       # Dev Dockerfile
│       ├── docker-compose.yml   # Engine 服務配置
│       ├── .env.example         # 環境變數範例
│       └── README.md            # Engine 說明文檔
│
├── comfyui-video-service/       # 影片生成服務 API
│   ├── backend/                 # FastAPI 後端
│   ├── frontend/                # 前端 UI
│   ├── workflow-templates/      # ComfyUI workflow 模板
│   ├── docker-compose.yml       # Dev 服務配置
│   ├── docker-compose.prod.yml  # Prod 服務配置
│   ├── .env.example             # 環境變數範例
│   └── README.md                # Service 說明文檔
│
├── comfyui_dev/                 # Dev 環境資料目錄
│   ├── ComfyUI/                 # ComfyUI 主程式
│   │   ├── main.py
│   │   ├── models/              # AI Models（不納入 git，檔案過大）
│   │   ├── custom_nodes/        # Custom nodes（納入 git）
│   │   ├── input/
│   │   ├── output/
│   │   └── user/                # User workflows
│   ├── .local/                  # 舊版前端套件（納入 git，覆蓋 image 內新版）
│   ├── custom_nodes/            # Custom nodes 備份（納入 git）
│   └── models/                  # 額外的 models 目錄（不納入 git）
│
├── comfyui_prod/                # Prod 環境資料目錄
│   ├── ComfyUI/
│   │   ├── main.py
│   │   ├── models/              # 與 dev 共享（不納入 git）
│   │   ├── custom_nodes/        # Custom nodes（納入 git）
│   │   ├── input/
│   │   ├── output/
│   │   └── user/                # User workflows
│   ├── .local/                  # 舊版前端套件（與 dev 一致）
│   ├── custom_nodes/            # Custom nodes 備份（納入 git）
│   └── models/                  # 與 dev 共享（不納入 git）
│
└── DEPLOYMENT.md                # 部署指南
```

## 🏗️ 系統架構

### 整體架構圖

```
┌─────────────────────────────────────────────────────────────┐
│                    Host Machine (192.168.7.212)             │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌─────────────────────┐         ┌─────────────────────┐   │
│  │  Dev Service        │         │  Prod Service       │   │
│  │  :8096              │         │  :8097              │   │
│  │  ┌───────────────┐  │         │  ┌───────────────┐  │   │
│  │  │ FastAPI       │  │         │  │ FastAPI       │  │   │
│  │  │ + Frontend    │  │         │  │ + Frontend    │  │   │
│  │  │ + Workflows   │  │         │  │ + Workflows   │  │   │
│  │  └───────┬───────┘  │         │  └───────┬───────┘  │   │
│  └──────────┼──────────┘         └──────────┼──────────┘   │
│             │                               │               │
│             │ comfyui-dev:8188              │ comfyui-test:8188
│             ▼                               ▼               │
│  ┌──────────────────────┐      ┌──────────────────────┐   │
│  │  Dev Engine          │      │  Prod Engine         │   │
│  │  :8189               │      │  :8190               │   │
│  │  ┌────────────────┐  │      │  ┌────────────────┐  │   │
│  │  │ ComfyUI Core   │  │      │  │ ComfyUI Core   │  │   │
│  │  │ Custom Nodes   │  │      │  │ Custom Nodes   │  │   │
│  │  └────────────────┘  │      │  └────────────────┘  │   │
│  └──────────┬───────────┘      └──────────┬───────────┘   │
│             │                              │               │
│             ▼                              ▼               │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              Data Layer (File System)                │  │
│  │  ┌──────────────────┐    ┌──────────────────┐       │  │
│  │  │ comfyui_dev/     │    │ comfyui_prod/    │       │  │
│  │  │ - ComfyUI/       │    │ - ComfyUI/       │       │  │
│  │  │ - custom_nodes/  │    │ - custom_nodes/  │       │  │
│  │  │ - models/        │◄───┤ (shared models)  │       │  │
│  │  │ - input/output/  │    │ - input/output/  │       │  │
│  │  └──────────────────┘    └──────────────────┘       │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### 服務端口

| 服務 | 端口 | 用途 | 連接到 |
|------|------|------|--------|
| Dev Service | 8096 | 開發測試 API | Dev Engine (8189) |
| Prod Service | 8097 | 生產環境 API | Prod Engine (8190) |
| Dev Engine | 8189 | ComfyUI 開發環境 | comfyui_dev/ |
| Prod Engine | 8190 | ComfyUI 生產環境 | comfyui_prod/ |

### Network Aliases

- **Dev Engine**: `comfyui-dev`
- **Prod Engine**: `comfyui-prod`, `comfyui-test` (向後兼容)
- **Network**: `comfyui_data_comfyui_network` (192.168.100.0/24)

## 🚀 快速開始

### 前置需求

- Docker & Docker Compose
- NVIDIA GPU + NVIDIA Container Toolkit
- 至少 100GB 可用磁碟空間（用於 models）
- 至少 16GB RAM

### 1. Clone 專案

```bash
git clone <your-repo-url>
cd <project-root>
```

### 2. 準備資料目錄

專案已包含 `comfyui_dev` 和 `comfyui_prod` 目錄結構，ComfyUI 程式碼和 custom_nodes 已在 git 中。

只需下載 models（models 檔案太大，不在 git 中）：

```bash
# 進入專案目錄
cd comfyui-platform

# 下載 models 到對應目錄
# 詳細清單請參考 MODELS.md
```

### 3. 設定環境變數

**ComfyUI Engine**:
```bash
cd comfyui/comfyui-engine
cp .env.example .env
# 編輯 .env，設定實際路徑
```

**Video Service**:
```bash
cd comfyui-video-service
cp .env.example .env
# 編輯 .env，設定實際路徑和 IP
```

### 4. 啟動服務

```bash
# 啟動 ComfyUI Engines
cd comfyui/comfyui-engine
docker compose up -d

# 啟動 Video Services
cd comfyui-video-service
docker compose up -d                          # Dev (8096)
docker compose -f docker-compose.prod.yml up -d  # Prod (8097)
```

### 5. 訪問服務

- **Dev Service**: http://YOUR_IP:8096
- **Prod Service**: http://YOUR_IP:8097
- **Dev Engine**: http://YOUR_IP:8189
- **Prod Engine**: http://YOUR_IP:8190

## 🎯 功能特性

### Animate Dance
- 將靜態圖片轉換為跳舞影片
- 支援自訂舞蹈動作參考影片
- 建議圖片尺寸：480 × 832 (9:16)

### Human Dance (SteadyDancer)
- 生成人物跳舞影片
- 更穩定的人物動作
- 建議圖片尺寸：720 × 1280 (9:16)

## 🔧 開發指南

### 修改 Workflow

Workflow 模板位於 `comfyui-video-service/workflow-templates/`:
- `wan-animate.json` - Animate Dance workflow
- `SteadyDancer.json` - Human Dance workflow

修改後重啟 service 即可生效。

### 新增 Custom Nodes

1. 在 `comfyui_dev/custom_nodes/` 或 `comfyui_prod/custom_nodes/` 安裝
2. 如需新增 Python 依賴，更新對應的 Dockerfile
3. 重建 Docker image
4. 重啟 container

### 同步 Dev 和 Prod 環境

```bash
# 同步 custom nodes（在專案根目錄執行）
rsync -av comfyui_prod/custom_nodes/ comfyui_dev/custom_nodes/

# 同步 workflows
rsync -av comfyui_prod/ComfyUI/user/default/workflows/ \
          comfyui_dev/ComfyUI/user/default/workflows/
```

## 📦 Models 管理

### Models 位置

- Dev: `comfyui_dev/models/`（相對於專案根目錄）
- Prod: `comfyui_prod/models/`（共享 dev 的 models）

### 新增 Models

1. 下載 model 檔案到對應目錄
2. 重啟 ComfyUI engine (如需要)
3. 在 workflow 中引用新 model

## 🔄 更新與維護

### 更新 ComfyUI

```bash
# 在專案根目錄執行
cd comfyui_dev/ComfyUI
git pull

cd ../../comfyui_prod/ComfyUI
git pull
```

### 更新 Docker Images

```bash
cd comfyui/comfyui-engine
docker compose build
docker compose up -d
```

### 備份重要資料

建議定期備份：
- `comfyui_*/custom_nodes/`
- `comfyui_*/ComfyUI/user/`
- Workflow templates
- 環境變數檔案（`.env`）

## 🐛 故障排除

### Container 無法啟動
1. 檢查 `.env` 路徑設定
2. 確認資料目錄存在
3. 查看 container 日誌：`docker logs <container-name>`

### Custom Nodes 載入失敗
1. 檢查 Python 依賴是否安裝
2. 查看 ComfyUI 日誌
3. 確認 custom nodes 版本相容性

### 任務執行失敗
1. 檢查 workflow JSON 格式
2. 確認 models 已下載
3. 查看 ComfyUI engine 日誌

### Dev 和 Prod 環境混淆
- Dev Service (8096) → Dev Engine (8189)
- Prod Service (8097) → Prod Engine (8190)
- 檢查環境變數 `COMFYUI_URL` 設定

## 📚 相關文檔

- [ComfyUI Engine README](comfyui/comfyui-engine/README.md)
- [Video Service README](comfyui-video-service/README.md)
- [部署指南](DEPLOYMENT.md)
- [Models 和 Custom Nodes 清單](MODELS.md)

## 🔐 安全注意事項

1. **環境變數**: `.env` 檔案包含敏感資訊，不要提交到 git
2. **Keycloak Secret**: 妥善保管 `KEYCLOAK_CLIENT_SECRET`
3. **Database**: 生產環境使用強密碼
4. **Network**: 適當設定防火牆規則

## 📝 授權

請根據專案需求添加授權資訊。

## 🤝 貢獻

歡迎提交 Issue 和 Pull Request。

## 📧 聯絡方式

請根據專案需求添加聯絡資訊。
