# 🐳 Container 部署指南

## ⚠️ 重要：停止現有服務

**目前發現有現有服務正在運行：**
- PID: 2507653
- 進程: `python3 main_simple.py`
- 端口: 8096
- 狀態: 運行中

**在啟動 container 之前，必須先停止現有服務！**

### 停止現有服務的方法

#### 方法 1：使用 kill 命令（推薦）
```bash
# 停止進程
kill 2507653

# 確認已停止
lsof -i :8096
```

#### 方法 2：如果進程在特定目錄運行
```bash
# 找到進程所在目錄
cd /home/buck.hsu@SUNSYS/comfyui-video-service/backend/app

# 使用 pkill（如果有多個實例）
pkill -f "main_simple.py"

# 確認已停止
curl http://localhost:8096/health
# 應該返回連接錯誤
```

---

## 🚀 Container 部署步驟

### 1. 確認環境

```bash
cd /home/buck.hsu@SUNSYS/comfyui-video-service

# 確認 ComfyUI container 正在運行
docker ps | grep comfyui-nightly

# 確認網絡存在
docker network ls | grep comfyui
```

### 2. 停止現有服務（必須先執行）

```bash
# 停止現有進程
kill 2507653

# 確認端口已釋放
lsof -i :8096
# 應該沒有輸出
```

### 3. 構建和啟動 Container

```bash
cd /home/buck.hsu@SUNSYS/comfyui-video-service

# 構建 image
docker-compose build

# 啟動服務
docker-compose up -d

# 查看日誌
docker-compose logs -f comfyui-video-service
```

### 4. 驗證服務

```bash
# 檢查 container 狀態
docker ps | grep comfyui-video-service

# 檢查健康狀態
curl http://localhost:8096/health

# 查看日誌
docker logs comfyui-video-service
```

### 5. 訪問服務

- **測試界面**: http://localhost:8096/
- **API 文檔**: http://localhost:8096/docs
- **健康檢查**: http://localhost:8096/health

---

## 📋 常用命令

### 查看日誌
```bash
# 實時日誌
docker-compose logs -f comfyui-video-service

# 或使用 docker logs
docker logs -f comfyui-video-service
```

### 重啟服務
```bash
docker-compose restart comfyui-video-service
```

### 停止服務
```bash
docker-compose stop comfyui-video-service
```

### 停止並移除
```bash
docker-compose down
```

### 重新構建（代碼更新後）
```bash
docker-compose build --no-cache
docker-compose up -d
```

---

## 🔧 配置說明

### 環境變數（可在 docker-compose.yml 中修改）

- `COMFYUI_URL`: ComfyUI 服務地址（container 內使用 `http://comfyui-nightly:8188`）
- `COMFYUI_WS_URL`: WebSocket 地址
- `API_PORT`: API 端口（預設 8096）
- `COMFYUI_INPUT_DIR`: ComfyUI input 目錄（container 內路徑）
- `COMFYUI_OUTPUT_DIR`: ComfyUI output 目錄（container 內路徑）

### Volume 掛載

- `/home/buck.hsu@SUNSYS/comfyui/comfyui-engine/ComfyUI/input` → `/app/comfyui_input`
- `/home/buck.hsu@SUNSYS/comfyui/comfyui-engine/ComfyUI/output` → `/app/comfyui_output`

---

## 🐛 故障排除

### 問題 1: 端口已被佔用

**錯誤**: `Bind for 0.0.0.0:8096 failed: port is already allocated`

**解決**:
```bash
# 確認是否有其他進程佔用
lsof -i :8096

# 停止佔用的進程
kill <PID>
```

### 問題 2: 無法連接到 ComfyUI

**錯誤**: `Failed to connect to ComfyUI`

**解決**:
```bash
# 確認 ComfyUI container 正在運行
docker ps | grep comfyui-nightly

# 確認網絡連接
docker network inspect comfyui-engine_comfyui_network

# 測試從 container 內連接
docker exec comfyui-video-service curl http://comfyui-nightly:8188/system_stats
```

### 問題 3: 文件上傳失敗

**錯誤**: `ComfyUI input directory not found`

**解決**:
```bash
# 確認目錄存在
ls -la /home/buck.hsu@SUNSYS/comfyui/comfyui-engine/ComfyUI/input

# 確認掛載正確
docker exec comfyui-video-service ls -la /app/comfyui_input
```

---

## 📝 注意事項

1. **停止現有服務**: 啟動 container 前必須停止現有的 Python 進程
2. **網絡配置**: Container 使用 `comfyui-engine_comfyui_network` 網絡與 ComfyUI 通信
3. **文件權限**: 確保掛載的目錄有適當的讀寫權限
4. **日誌查看**: 使用 `docker-compose logs` 查看詳細日誌

---

**部署完成後，服務將在 http://localhost:8096 運行**



