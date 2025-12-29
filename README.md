# ComfyUI 影片生成服務 Monorepo

基於 ComfyUI 的統一影片生成服務架構。

## 📁 專案結構

```
comfyui/
├── comfyui-engine/          # ComfyUI 核心引擎
│   ├── docker-compose.yml   # ComfyUI 服務配置
│   ├── Dockerfile.nightly   # Nightly 版本
│   └── Dockerfile.dev       # 開發版本
│
└── video-service/           # 統一影片生成 API 服務
    ├── backend/             # FastAPI 後端
    │   ├── app/            # 主應用程式
    │   └── services/       # 業務邏輯
    ├── frontend/           # 測試前端
    ├── workflow-templates/ # ComfyUI Workflow 模板
    └── docker-compose.yml  # 服務配置（含資料庫、認證）
```

## 🎯 服務說明

### **comfyui-engine** - ComfyUI 核心引擎

ComfyUI AI 引擎的基礎設施，提供 GPU 運算和 Workflow 執行能力。

**服務：**
- `comfyui-dev`: 開發版本 (Port 8188)
- `comfyui-nightly`: 穩定版本 (Port 8189) ⭐ 推薦使用

**網路：**
- 網路名稱: `comfyui_network`
- 子網段: `192.168.100.0/24`（避免 VPN 衝突）

**啟動：**
```bash
cd comfyui-engine
docker compose up -d comfyui-nightly
```

---

### **video-service** - 統一影片生成 API 服務

提供友好的 REST API 和 Web 界面，統一處理多種影片生成需求。

**功能：**
- ✅ **V1 API**: Wan-Animate 舞蹈動畫生成
- ✅ **V2 API**: OVI 文字轉影片生成
- ✅ PostgreSQL 資料庫支援
- ✅ Keycloak 身份認證
- ✅ 多版本 Workflow Mapper

**服務 Port：**
- API 服務: `8097`
- PostgreSQL: `5433`
- Keycloak: `8084`

**啟動：**
```bash
cd video-service
docker compose up -d
```

**API 端點：**
- V1 (Wan-Animate): `POST http://localhost:8097/api/v1/generate`
- V2 (OVI): `POST http://localhost:8097/api/v2/generate`
- 測試界面: `http://localhost:8097/`

---

## 🚀 快速開始

### **完整部署流程**

```bash
# 1. 啟動 ComfyUI 引擎
cd /home/buck.hsu@SUNSYS/comfyui/comfyui-engine
docker compose up -d comfyui-nightly

# 2. 等待 ComfyUI 啟動完成（約 30 秒）
docker logs -f comfyui-nightly

# 3. 啟動影片服務
cd /home/buck.hsu@SUNSYS/comfyui/video-service
docker compose up -d

# 4. 檢查服務狀態
docker ps | grep comfyui
```

### **驗證部署**

```bash
# 檢查 ComfyUI 引擎
curl http://localhost:8189/system_stats

# 檢查影片服務
curl http://localhost:8097/health

# 檢查網路連接
docker network inspect comfyui_network
```

---

## 🔄 服務架構

```
┌─────────────────────────────────────────┐
│  comfyui-engine/                        │
│  ┌──────────────────────────────────┐   │
│  │ comfyui-nightly (8189)           │   │  ← GPU 運算
│  │ - AI 模型載入                     │   │
│  │ - Workflow 執行                  │   │
│  └──────────────────────────────────┘   │
│        ↑ network: comfyui_network       │
└────────┼────────────────────────────────┘
         │
         │ (API 呼叫)
         │
┌────────┴────────────────────────────────┐
│  video-service/                         │
│  ┌──────────────────────────────────┐   │
│  │ API Service (8097)               │   │  ← 業務邏輯
│  │ - V1: Wan-Animate                │   │
│  │ - V2: OVI                        │   │
│  │ - 使用者認證                      │   │
│  │ - 任務管理                        │   │
│  └──────────────────────────────────┘   │
│  ┌──────────────────────────────────┐   │
│  │ PostgreSQL (5433)                │   │  ← 資料儲存
│  └──────────────────────────────────┘   │
│  ┌──────────────────────────────────┐   │
│  │ Keycloak (8084)                  │   │  ← 身份認證
│  └──────────────────────────────────┘   │
└─────────────────────────────────────────┘
```

---

## 📊 Port 分配表

| 服務 | Port | 說明 |
|------|------|------|
| ComfyUI Dev | 8188 | 開發版 ComfyUI |
| ComfyUI Nightly | 8189 | 穩定版 ComfyUI ⭐ |
| Video API | 8097 | 影片生成 API |
| PostgreSQL | 5433 | 資料庫 |
| Keycloak | 8084 | 身份認證 |

---

## 🔧 維護指令

### **查看日誌**
```bash
# ComfyUI 引擎
docker logs -f comfyui-nightly

# 影片服務
docker logs -f comfyui-video-service-ovi
```

### **重啟服務**
```bash
# 重啟 ComfyUI
cd comfyui-engine
docker compose restart comfyui-nightly

# 重啟影片服務
cd video-service
docker compose restart
```

### **停止服務**
```bash
# 停止所有服務
cd video-service && docker compose down
cd ../comfyui-engine && docker compose down
```

---

## 📝 開發說明

### **修改程式碼**

video-service 支援程式碼熱更新：
```bash
# 修改 backend 或 frontend 程式碼
# 變更會自動同步到容器內
```

### **資料庫遷移**

```bash
# 進入容器
docker exec -it comfyui-video-service-ovi bash

# 執行遷移
alembic upgrade head
```

---

## 🔗 相關連結

- ComfyUI 官方: https://github.com/comfyanonymous/ComfyUI
- GitLab Repo: git@gitlab.owgps.net:lmm/animate_dance.git

---

## 📜 版本歷史

- **2024-12-29**: 重構目錄結構，移除 animate-dance-service，整合為統一服務
- **2024-12-08**: 新增 OVI 支援、資料庫、認證系統
- **2024-11-xx**: 初始 Monorepo 建立

---

## 📄 授權

MIT License

