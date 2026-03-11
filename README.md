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
┌────────────────────────────────────────────────────────────────────┐
│                     Host Machine (192.168.7.212)                   │
│                                                                    │
│  ┌─ Infra (共用) ───────────────────────────────────────────────┐  │
│  │  ovi-postgres :5433    ← PostgreSQL（使用紀錄 / history）     │  │
│  │  ovi-keycloak :8084    ← Keycloak（身份認證 / SSO）           │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                    │
│  ┌─ Dev ────────────────────┐   ┌─ Prod ───────────────────────┐   │
│  │                          │   │                              │   │
│  │  Video Service :8096     │   │  Video Service :8097         │   │
│  │  ┌────────────────────┐  │   │  ┌────────────────────────┐  │   │
│  │  │ FastAPI + Frontend │  │   │  │ FastAPI + Frontend     │  │   │
│  │  │ Workflow Templates │  │   │  │ Workflow Templates     │  │   │
│  │  │                    │  │   │  │                        │  │   │
│  │  │ /app/comfyui_input │──┤   │  │ /app/comfyui_input    │──┤   │
│  │  │ /app/comfyui_output│  │   │  │ /app/comfyui_output   │  │   │
│  │  └────────┬───────────┘  │   │  └────────┬─────────────┘  │   │
│  │           │              │   │           │                │   │
│  │           │comfyui-dev   │   │           │comfyui-prod    │   │
│  │           │:8188         │   │           │:8188           │   │
│  │           ▼              │   │           ▼                │   │
│  │  Engine :8189            │   │  Engine :8190              │   │
│  │  ┌────────────────────┐  │   │  ┌────────────────────┐    │   │
│  │  │ ComfyUI Core       │  │   │  │ ComfyUI Core       │    │   │
│  │  │ Custom Nodes       │  │   │  │ Custom Nodes       │    │   │
│  │  │ /root/ComfyUI/     │  │   │  │ /root/ComfyUI/     │    │   │
│  │  └────────┬───────────┘  │   │  └────────┬───────────┘    │   │
│  └───────────┼──────────────┘   └───────────┼────────────────┘   │
│              │                              │                    │
│              ▼                              ▼                    │
│  ┌───────────────────────────────────────────────────────────┐   │
│  │                  Data Layer (Volume Mounts)               │   │
│  │                                                           │   │
│  │  comfyui_dev/                comfyui_prod/                │   │
│  │  ├── ComfyUI/                ├── ComfyUI/                 │   │
│  │  │   ├── input/  ◄──(rw)── Service 寫入圖片/影片           │   │
│  │  │   ├── output/ ──(ro)──► Service 讀取生成結果            │   │
│  │  │   ├── models/             │   ├── models/ (ro 共享 dev)│   │
│  │  │   └── custom_nodes/       │   └── custom_nodes/        │   │
│  │  ├── models/                 ├── models/ (ro 共享 dev)    │   │
│  │  └── .local/                 └── .local/                  │   │
│  └───────────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────────┘
```

### Port 分配表

| 服務 | 端口 | 用途 | 連接到 |
|------|------|------|--------|
| Dev Video Service | 8096 | 開發測試 WebUI | Dev Engine (comfyui-dev:8188) |
| Prod Video Service | 8097 | 生產環境 WebUI | Prod Engine (comfyui-prod:8188) |
| Dev Comfyui Engine | 8189 | ComfyUI 開發環境 | comfyui_dev/ → /root |
| Prod Comfyui Engine | 8190 | ComfyUI 生產環境 | comfyui_prod/ → /root |
| PostgreSQL | 5433 | 使用紀錄 / History | ovi-postgres |
| Keycloak | 8084 | 身份認證 / SSO | ovi-keycloak |

### 檔案路徑對應（Service ↔ Engine ↔ Host）

以 Dev 環境為例，Service 上傳檔案後 Engine 能直接讀取，因為它們掛載同一個 host 目錄：

```
Host (comfyui_dev/ComfyUI/)    Service Container        Engine Container
─────────────────────────────  ───────────────────────  ─────────────────
input/                     ←→  /app/comfyui_input (rw)  /root/ComfyUI/input/
output/                    ←→  /app/comfyui_output (ro) /root/ComfyUI/output/
models/                        （不掛載）                /root/ComfyUI/models/
custom_nodes/                  （不掛載）                /root/ComfyUI/custom_nodes/
user/                          （不掛載）                /root/ComfyUI/user/
```

### Network 與 Container 間通訊

- **Docker Network**: `comfyui_data_comfyui_network` (192.168.100.0/24)
- Service 透過 network alias 連接 Engine（不走 host port）：
  - Dev Service → `http://comfyui-dev:8188`
  - Prod Service → `http://comfyui-prod:8188`
- Service 連接 DB/Auth（同一 network）：
  - PostgreSQL → `postgresql://ovi_user:***@ovi-postgres:5432/ovi_db`
  - Keycloak → `http://ovi-keycloak:8080`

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

若為**新機器**且尚未有 Keycloak、PostgreSQL，請先在專案根目錄執行：  
`docker network create comfyui_data_comfyui_network`（若不存在）  
`docker compose -f docker-compose.infra.yml up -d`  
詳見 [DEPLOYMENT.md](DEPLOYMENT.md)「新機器或缺少 Keycloak/PostgreSQL 時」。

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

## 📡 API Guidance

### Video Service API

Dev 和 Prod 跑的是**同一套程式碼**（Unified Service），差異僅在於後端連接的 ComfyUI Engine 不同：

| 環境 | Base URL | 對應 Engine |
|------|----------|-------------|
| Dev | `http://<YOUR_IP>:8096` | Dev Engine :8189 |
| Prod | `http://<YOUR_IP>:8097` | Prod Engine :8190 |

**Content-Type**: `multipart/form-data`（generate 端點使用 File + Form upload）

**認證方式**: JWT（JSON Web Token），透過 Keycloak 取得使用者 Token

```
Header: { "Authorization": "Bearer <keycloak_token>" }
```

> 以下範例以 Dev（:8096）為例，Prod 將 port 換為 8097 即可。

---

#### 影片生成端點

| Method | Endpoint | Service | Description |
|--------|----------|---------|-------------|
| POST | `/api/v1/generate` | Animate Dance | 靜態圖 + 參考角色 + 舞蹈影片 → 跳舞影片 |
| POST | `/api/steadydancer/generate` | SteadyDancer | 人物圖 + 舞蹈影片 → 穩定跳舞影片 |
| POST | `/api/generate` | Ovi | 影像 → 含音訊的影片生成 |

#### 任務查詢 / 結果端點（通用，所有 service 共享）

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/status/{task_id}` | 查詢指定任務的狀態與進度 |
| GET | `/api/result/{task_id}` | 取得已完成任務的影片結果 |
| GET | `/api/tasks` | 列出當前使用者的所有任務（Active + DB History） |
| GET | `/api/queue` | 取得 ComfyUI 佇列狀態（running / pending） |
| GET | `/api/view?filename=&subfolder=&type=` | 預覽影片（代理 ComfyUI，無需認證） |
| GET | `/api/download/{task_id}/video?filename=` | 下載影片（記錄下載統計） |
| GET | `/health` | 健康檢查 |

> `/api/v1/queue` 和 `/api/v1/status/{task_id}` 是 `/api/queue` 和 `/api/status/{task_id}` 的 alias，行為完全相同。

---

#### POST `/api/v1/generate` — Animate Dance

<details>
<summary>參數說明與範例</summary>

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| image_file | file | ✅ | — | 背景影像檔案 |
| reference_file | file | ✅ | — | 參考角色影像檔案 |
| video_file | file | ✅ | — | 參考跳舞影片檔案 |
| prompt | string | ❌ | `"A girl is dancing"` | 影片生成提示詞 |
| negative_prompt | string | ❌ | （長文本） | 負面提示詞 |
| frame_rate | int | ❌ | `24` | 輸出影片 FPS |
| workflow_template | string | ❌ | `"wan-animate"` | Workflow 模板名稱 |

```bash
curl -X POST http://<YOUR_IP>:8096/api/v1/generate \
  -H "Authorization: Bearer <token>" \
  -F "image_file=@dancer.png" \
  -F "reference_file=@reference.png" \
  -F "video_file=@dance_motion.mp4" \
  -F "prompt=A girl is dancing gracefully" \
  -F "frame_rate=30"
```

</details>

#### POST `/api/steadydancer/generate` — SteadyDancer

<details>
<summary>參數說明與範例</summary>

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| image_file | file | ✅ | — | 人物影像檔案 |
| video_file | file | ✅ | — | 參考跳舞影片檔案 |
| prompt | string | ❌ | `"Human is dancing."` | 影片生成提示詞 |
| negative_prompt | string | ❌ | （長文本） | 負面提示詞 |
| frame_rate | int | ❌ | `30` | 輸出影片 FPS |
| seed | int | ❌ | `null` | 隨機種子（可重現結果） |

```bash
curl -X POST http://<YOUR_IP>:8096/api/steadydancer/generate \
  -H "Authorization: Bearer <token>" \
  -F "image_file=@person.png" \
  -F "video_file=@dance.mp4" \
  -F "prompt=Human is dancing." \
  -F "frame_rate=30"
```

</details>

#### POST `/api/generate` — Ovi

<details>
<summary>參數說明與範例</summary>

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| image_file | file | ✅ | — | 輸入影像檔案 |
| positive_prompt | string | ❌ | （預設文本） | 正面提示詞 |
| negative_prompt | string | ❌ | （預設文本） | 負面提示詞 |
| audio_positive_prompt | string | ❌ | （預設文本） | 音訊正面提示詞 |
| audio_negative_prompt | string | ❌ | （預設文本） | 音訊負面提示詞 |
| num_frames | int | ❌ | `241` | 輸出幀數 |
| audio_length | int | ❌ | `300` | 音訊長度 |
| frame_rate | int | ❌ | `24` | 輸出影片 FPS |
| seed | int | ❌ | `null` | 隨機種子 |
| width | int | ❌ | `960` | 輸出寬度 |
| height | int | ❌ | `960` | 輸出高度 |

```bash
curl -X POST http://<YOUR_IP>:8096/api/generate \
  -H "Authorization: Bearer <token>" \
  -F "image_file=@input.png" \
  -F "positive_prompt=A person speaking" \
  -F "frame_rate=24"
```

</details>

---

#### Response 格式

<details>
<summary>TaskResponse — 提交任務後回傳</summary>

```json
{
  "task_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "status": "pending",
  "message": "Task submitted successfully"
}
```

</details>

<details>
<summary>StatusResponse — GET /api/status/{task_id}</summary>

`status` 值為 `"pending"` | `"running"` | `"completed"` | `"error"`

```json
{
  "task_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "status": "running",
  "progress": 45.0,
  "result": null,
  "queue_position": 2,
  "tasks_ahead": 1
}
```

當 `status` 為 `"completed"` 時，`result` 會包含影片資訊：

```json
{
  "result": {
    "success": true,
    "videos": [
      {"filename": "output.mp4", "subfolder": "", "type": "output", "url": "/api/view?filename=output.mp4&type=output"}
    ]
  }
}
```

</details>

<details>
<summary>ResultResponse — GET /api/result/{task_id}</summary>

```json
{
  "task_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "status": "completed",
  "videos": [
    {
      "filename": "output_001.mp4",
      "subfolder": "",
      "type": "output",
      "format": "mp4",
      "url": "/api/view?filename=output_001.mp4&type=output"
    }
  ],
  "outputs": {}
}
```

</details>

<details>
<summary>QueueInfoResponse — GET /api/queue</summary>

```json
{
  "success": true,
  "running_count": 1,
  "pending_count": 1,
  "running_tasks": [{"queue_number": 0, "prompt_id": "abc-123"}],
  "pending_tasks": [{"queue_number": 1, "prompt_id": "def-456", "position": 1}]
}
```

</details>

<details>
<summary>TasksResponse — GET /api/tasks</summary>

回傳當前使用者的 Active Tasks（記憶體）+ History Tasks（資料庫），依 `created_at` 倒序排列。

`service_name` 值為 `"wan-animate"` | `"steadydancer"` | `"ovi-t2v"`

```json
{
  "tasks": [
    {
      "task_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "status": "completed",
      "progress": 100,
      "created_at": "2025-12-09T07:46:33.219463",
      "service_name": "wan-animate"
    },
    {
      "task_id": "yyyyyyyy-yyyy-yyyy-yyyy-yyyyyyyyyyyy",
      "status": "pending",
      "progress": 0,
      "created_at": "2025-12-09T08:10:00.000000",
      "service_name": "steadydancer"
    }
  ]
}
```

</details>

---

### ComfyUI Engine API

可參考官方 API 文件：[ComfyUI server.py](https://github.com/comfyanonymous/ComfyUI/blob/master/server.py)

| 環境 | Base URL |
|------|----------|
| Dev | `http://<YOUR_IP>:8189` |
| Prod | `http://<YOUR_IP>:8190` |

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/prompt` | 提交 workflow JSON 到 ComfyUI 執行 |
| GET | `/history/` | 列出所有任務歷史 |
| GET | `/history/{prompt_id}` | 查詢指定任務是否在歷史中 |
| GET | `/queue` | 獲得正在執行及等待中的任務 |
| GET | `/view?filename=&subfolder=&type=` | 預覽 / 取得影片結果 |

> **注意**: ComfyUI Engine API 無需 JWT 認證，通常只由 Video Service 內部呼叫。外部使用者應透過 Video Service API 操作。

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

### Dev 和 Prod 環境混淆
- Dev Service (8096) → Dev Engine (8189)
- Prod Service (8097) → Prod Engine (8190)
- 檢查環境變數 `COMFYUI_URL` 設定

## 📚 相關文檔

- [ComfyUI Engine README](comfyui/comfyui-engine/README.md)
- [Video Service README](comfyui-video-service/README.md)
- [部署指南](DEPLOYMENT.md)
- [Models 和 Custom Nodes 清單](MODELS.md)

