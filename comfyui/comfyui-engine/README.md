# ComfyUI Engine

ComfyUI 引擎的 Docker 容器化環境，支援 Dev 和 Production 兩種部署模式。

## 📋 目錄結構

```
comfyui-engine/
├── Dockerfile              # Production 環境的 Dockerfile
├── Dockerfile.dev          # Dev 環境的 Dockerfile
├── docker-compose.yml      # Docker Compose 配置
├── .env.example            # 環境變數範例
├── .env                    # 環境變數（需自行創建，不納入 git）
└── README.md               # 本文件
```

## 🏗️ 架構說明

### Production Engine (comfyui-prod-engine)
- **Port**: 8190 (host) → 8188 (container)
- **Network Alias**: `comfyui-prod`, `comfyui-test`
- **Dockerfile**: `Dockerfile`
- **用途**: 生產環境使用，穩定版本

### Dev Engine (comfyui-dev-engine)
- **Port**: 8189 (host) → 8188 (container)
- **Network Alias**: `comfyui-dev`
- **Dockerfile**: `Dockerfile.dev`
- **用途**: 開發測試使用

## 🚀 快速開始

### 1. 環境準備

```bash
# 複製環境變數範例
cp .env.example .env

# 編輯 .env，設定你的實際路徑
nano .env
```

**必須設定的環境變數**：
```bash
COMFYUI_PROD_DIR=/path/to/your/comfyui_prod
COMFYUI_DEV_DIR=/path/to/your/comfyui_dev
```

### 2. 資料目錄準備

在 host 機器上準備 ComfyUI 資料目錄：

```bash
# Production 目錄結構
comfyui_prod/
├── ComfyUI/              # ComfyUI 主程式
│   ├── main.py
│   ├── models/
│   ├── input/
│   ├── output/
│   └── user/
└── custom_nodes/         # Custom nodes

# Dev 目錄結構
comfyui_dev/
├── ComfyUI/
│   ├── main.py
│   ├── models/
│   ├── input/
│   ├── output/
│   └── user/
├── custom_nodes/
└── models/               # 可與 prod 共享
```

### 3. 啟動服務

```bash
# 啟動 Production Engine
docker compose up -d comfyui-prod-engine

# 啟動 Dev Engine
docker compose up -d comfyui-dev-engine

# 同時啟動兩個
docker compose up -d
```

### 4. 驗證

```bash
# 檢查容器狀態
docker ps | grep comfyui

# 查看 Production Engine 日誌
docker logs comfyui-prod-engine

# 查看 Dev Engine 日誌
docker logs comfyui-dev-engine
```

訪問：
- Production: http://YOUR_IP:8190
- Dev: http://YOUR_IP:8189

## 🔧 技術規格

### 基礎環境
- **Base Image**: `nvidia/cuda:12.4.1-cudnn-devel-ubuntu22.04`
- **Python**: 3.12.9 (從源碼編譯)
- **PyTorch**: 2.8.0+cu128
- **CUDA**: 12.8

### 已安裝的套件

**ComfyUI 核心**:
- `comfyui-frontend-package`, `comfyui-embedded-docs`
- 注意：`comfyui-workflow-templates` 目前未安裝，由 `.local/` 中的舊版前端覆蓋

**AI / ML 框架**:
- `torch==2.8.0+cu128`, `torchvision`, `torchaudio`
- `transformers==5.2.0`（版本鎖定，避免 custom nodes 自動降版）
- `accelerate`, `diffusers`, `compel`
- `onnx`, `onnxruntime-gpu`, `peft`, `gguf`
- `SageAttention`（從源碼編譯）

**Custom Nodes 依賴**:
- `insightface`, `segment_anything`, `facexlib`, `open_clip_torch`
- `pynvml`, `ultralytics`, `moviepy`, `pyloudnorm`
- `opencv-contrib-python`（需 contrib 版本，LayerStyle 節點用到 `ximgproc`）
- `blend_modes`, `colour-science`, `PyMatting`, `scikit-image`

**工具 / 其他**:
- `GitPython`, `typer`, `rich`, `PyGithub`, `toml`

## 📦 Models 共享

Production Engine 會共享 Dev 的 models 目錄（唯讀），節省磁碟空間：

```yaml
volumes:
  - ${COMFYUI_PROD_DIR}:/root:rw
  - ${COMFYUI_DEV_DIR}/models:/root/models:ro
  - ${COMFYUI_DEV_DIR}/ComfyUI/models:/root/ComfyUI/models:ro
```

## 🔄 更新與維護

### 重建 Image

```bash
# 重建 Production Image
docker compose build comfyui-prod-engine

# 重建 Dev Image
docker compose build comfyui-dev-engine
```

### 更新 Custom Nodes

```bash
# 進入容器
docker exec -it comfyui-prod-engine bash

# 使用 ComfyUI Manager 更新
# 或手動更新 custom_nodes 目錄
```

### 同步 Custom Nodes (Dev ← Prod)

```bash
rsync -av /path/to/comfyui_prod/custom_nodes/ /path/to/comfyui_dev/custom_nodes/
```

## 🌐 Network 配置

兩個 Engine 都連接到 `comfyui_data_comfyui_network`：

- **Subnet**: 192.168.100.0/24
- **Gateway**: 192.168.100.1

Network Aliases:
- Production: `comfyui-prod`, `comfyui-test` (向後兼容)
- Dev: `comfyui-dev`

## ⚠️ 注意事項

1. **GPU 需求**: 需要 NVIDIA GPU 和 Docker GPU 支援
2. **磁碟空間**: Models 和 outputs 會佔用大量空間
3. **記憶體**: 建議至少 16GB RAM
4. **環境變數**: `.env` 檔案不會納入 git，需自行創建

## 🐛 常見問題

### Q: Container 啟動失敗？
A: 檢查 `.env` 中的路徑是否正確存在

### Q: 啟動時顯示 `comfyui-workflow-templates is not installed`？
A: 這是預期行為。目前 Dockerfile 刻意不安裝 `comfyui-workflow-templates`，
因為新版前端與該套件不相容會導致 crash。取而代之，透過 `comfyui_dev/.local/` 
和 `comfyui_prod/.local/` 中的舊版 `comfyui_frontend_package` (1.27.7) 覆蓋 
Docker image 內的新版前端，讓 ComfyUI 正常運作。

如果在新環境部署時看到前端錯誤 `TypeError: Cannot read properties of undefined (reading 'addEventListener')`，
請確認 `.local/` 目錄已從 git 正確拉取。

### Q: Custom nodes 載入失敗？
A: 檢查 Python 依賴是否安裝，查看 container 日誌

### Q: Network 衝突？
A: 確保使用正確的 network 名稱 `comfyui_data_comfyui_network`

## 📚 相關文檔

- [ComfyUI 官方文檔](https://github.com/comfyanonymous/ComfyUI)
- [Docker Compose 文檔](https://docs.docker.com/compose/)
- [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/)
