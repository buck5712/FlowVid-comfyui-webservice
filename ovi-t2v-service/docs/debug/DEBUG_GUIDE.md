# 服務調試指南

## 查看服務狀態和日誌

### 1. 查看 FastAPI 服務日誌

```bash
# 查看最近的日誌（最後 50 行）
docker logs --tail 50 comfyui-video-service

# 實時查看日誌（跟隨模式）
docker logs -f comfyui-video-service

# 查看特定時間範圍的日誌
docker logs --since 10m comfyui-video-service

# 查看包含錯誤的日誌
docker logs comfyui-video-service 2>&1 | grep -i error
```

### 2. 查看 ComfyUI 服務日誌

```bash
# 查看 ComfyUI 日誌
docker logs --tail 50 comfyui-nightly

# 實時查看
docker logs -f comfyui-nightly
```

### 3. 測試 API 端點

#### 測試健康檢查
```bash
curl http://localhost:8096/health
```

#### 測試任務狀態
```bash
# 替換 TASK_ID 為實際的任務 ID
curl http://localhost:8096/api/status/TASK_ID | python3 -m json.tool
```

#### 測試隊列狀態
```bash
curl http://localhost:8096/api/queue | python3 -m json.tool
```

#### 測試歷史記錄
```bash
curl http://localhost:8096/api/history | python3 -m json.tool
```

### 4. 透過 nginx 測試（如果配置了）

```bash
# 替換為實際的 nginx URL
curl http://aiad.owgps.net/api/status/TASK_ID | python3 -m json.tool
curl http://aiad.owgps.net/api/queue | python3 -m json.tool
curl http://aiad.owgps.net/api/history | python3 -m json.tool
```

### 5. 直接測試 ComfyUI API

```bash
# 在 container 內測試
docker exec comfyui-nightly curl -s http://localhost:8188/history | python3 -m json.tool | head -50

# 測試特定任務
docker exec comfyui-nightly curl -s http://localhost:8188/history/TASK_ID | python3 -m json.tool

# 測試隊列
docker exec comfyui-nightly curl -s http://localhost:8188/queue | python3 -m json.tool
```

### 6. 檢查服務狀態

```bash
# 查看所有相關容器狀態
docker ps | grep -E "comfyui|video-service"

# 查看容器詳細信息
docker inspect comfyui-video-service

# 查看容器環境變數
docker exec comfyui-video-service env | grep -E "COMFYUI|API"

# 查看容器內的配置
docker exec comfyui-video-service python -c "from backend.app.config import settings; print('comfyui_url:', settings.comfyui_url); print('comfyui_public_url:', getattr(settings, 'comfyui_public_url', 'NOT SET'))"
```

### 7. 檢查網路連接

```bash
# 測試從 FastAPI 服務連接到 ComfyUI
docker exec comfyui-video-service curl -s http://comfyui-nightly:8188/system_stats | python3 -m json.tool

# 測試從主機連接到 FastAPI
curl -s http://localhost:8096/health | python3 -m json.tool
```

### 8. 查看前端請求（瀏覽器開發者工具）

1. 開啟瀏覽器開發者工具（F12）
2. 切換到 **Network** 標籤
3. 重新載入頁面或觸發操作
4. 查看 API 請求：
   - `/api/status/{task_id}` - 任務狀態
   - `/api/queue` - 隊列狀態
   - `/api/history` - 歷史記錄
5. 點擊請求查看：
   - **Request URL** - 請求的完整 URL
   - **Status Code** - 狀態碼（200, 404, 500 等）
   - **Response** - 響應內容
   - **Headers** - 請求頭和響應頭

### 9. 常見問題排查

#### 問題：Task Status 顯示 pending，但實際已完成

**檢查步驟**：
1. 直接查詢 ComfyUI 歷史：
   ```bash
   docker exec comfyui-nightly curl -s http://localhost:8188/history/TASK_ID | python3 -m json.tool
   ```
2. 檢查 FastAPI 日誌：
   ```bash
   docker logs --tail 100 comfyui-video-service | grep TASK_ID
   ```
3. 測試 API 端點：
   ```bash
   curl http://localhost:8096/api/status/TASK_ID | python3 -m json.tool
   ```

#### 問題：API 返回 500 錯誤

**檢查步驟**：
1. 查看詳細錯誤日誌：
   ```bash
   docker logs --tail 100 comfyui-video-service | grep -A 10 "ERROR\|Exception\|Traceback"
   ```
2. 檢查 Pydantic 驗證錯誤：
   ```bash
   docker logs comfyui-video-service 2>&1 | grep -i "validation\|pydantic"
   ```

#### 問題：透過 nginx 無法訪問

**檢查步驟**：
1. 測試直接訪問（繞過 nginx）：
   ```bash
   curl http://localhost:8096/api/status/TASK_ID
   ```
2. 測試透過 nginx：
   ```bash
   curl http://aiad.owgps.net/api/status/TASK_ID
   ```
3. 檢查 nginx 日誌：
   ```bash
   # nginx 日誌通常在 /var/log/nginx/ 或容器內
   docker exec nginx-container tail -f /var/log/nginx/access.log
   docker exec nginx-container tail -f /var/log/nginx/error.log
   ```

### 10. 快速診斷腳本

創建一個診斷腳本 `debug.sh`：

```bash
#!/bin/bash
TASK_ID="2f3ff468-e794-452c-baef-45611f905758"

echo "=== FastAPI 服務狀態 ==="
curl -s http://localhost:8096/health | python3 -m json.tool

echo -e "\n=== 任務狀態（FastAPI）==="
curl -s http://localhost:8096/api/status/$TASK_ID | python3 -m json.tool

echo -e "\n=== ComfyUI 歷史（直接查詢）==="
docker exec comfyui-nightly curl -s http://localhost:8188/history/$TASK_ID | python3 -m json.tool | head -30

echo -e "\n=== 隊列狀態 ==="
curl -s http://localhost:8096/api/queue | python3 -m json.tool

echo -e "\n=== 最近日誌（最後 20 行）==="
docker logs --tail 20 comfyui-video-service
```

執行：
```bash
chmod +x debug.sh
./debug.sh
```

## 修復的問題

### 問題：`get_task_status` 缺少 return 語句

**修復**：在 `get_task_status` 函數中，當任務在 `tasks_store` 中時，添加了統一的 return 語句，確保總是返回 `StatusResponse`。

**影響**：
- ✅ 修復了 500 錯誤
- ✅ 任務狀態現在可以正確返回
- ✅ 不影響其他功能



