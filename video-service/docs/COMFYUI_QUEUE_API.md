# 🔄 ComfyUI Queue API 完整指南

ComfyUI 提供完整的 Queue 管理 API，可以獲取任務佇列、歷史記錄等資訊。

---

## 📡 可用的 Queue 相關 API

### 1. **GET `/queue`** - 獲取當前佇列狀態

**請求:**
```bash
curl http://localhost:8189/queue
```

**回應範例:**
```json
{
  "queue_running": [
    [
      123,                          // 佇列編號
      "abc-123-prompt-id",          // prompt_id
      {
        "prompt": {...},            // workflow 內容
        "extra_data": {...},
        "client_id": "uuid..."
      },
      {
        "outputs": {}
      }
    ]
  ],
  "queue_pending": [
    [
      124,
      "def-456-prompt-id",
      {...},
      {...}
    ],
    [
      125,
      "ghi-789-prompt-id",
      {...},
      {...}
    ]
  ]
}
```

**欄位說明:**
- `queue_running`: 正在執行的任務 (通常只有 1 個)
- `queue_pending`: 等待執行的任務佇列
- 每個項目是陣列: `[序號, prompt_id, 提交資料, 輸出資料]`

---

### 2. **GET `/history`** - 獲取所有歷史記錄

**請求:**
```bash
curl http://localhost:8189/history
```

**回應範例:**
```json
{
  "abc-123-prompt-id": {
    "prompt": [...],              // 原始 workflow
    "outputs": {
      "67": {                     // 節點 ID
        "images": [
          {
            "filename": "ComfyUI_00001_.mp4",
            "subfolder": "",
            "type": "output"
          }
        ]
      }
    },
    "status": {
      "status_str": "success",
      "completed": true,
      "messages": [...]
    }
  },
  "def-456-prompt-id": {...}
}
```

---

### 3. **GET `/history/{prompt_id}`** - 獲取特定任務歷史

**請求:**
```bash
curl http://localhost:8189/history/abc-123-prompt-id
```

**回應範例:**
```json
{
  "abc-123-prompt-id": {
    "prompt": [...],
    "outputs": {
      "67": {
        "images": [...]
      }
    },
    "status": {...}
  }
}
```

---

### 4. **POST `/queue`** - 清空佇列 (DELETE 操作)

**請求:**
```bash
# 刪除特定任務
curl -X POST http://localhost:8189/queue \
  -H "Content-Type: application/json" \
  -d '{"delete": ["prompt_id_1", "prompt_id_2"]}'

# 清空整個佇列
curl -X POST http://localhost:8189/queue \
  -H "Content-Type: application/json" \
  -d '{"clear": true}'
```

**回應:**
```json
{
  "deleted": ["prompt_id_1", "prompt_id_2"]
}
```

---

### 5. **POST `/interrupt`** - 中斷當前執行的任務

**請求:**
```bash
curl -X POST http://localhost:8189/interrupt
```

**回應:**
```json
{
  "success": true
}
```

---

## 🔧 在我們的服務中的應用

### 目前的實作 (已包含)

在 `backend/services/comfyui_client.py` 的 `check_progress()` 方法中：

```python
async def check_progress(self, prompt_id: str) -> Dict[str, Any]:
    # 1. 先檢查是否已完成 (查詢 history)
    response = await client.get(f"{self.base_url}/history/{prompt_id}")
    history = response.json()
    
    if prompt_id in history:
        return {"status": "completed", "progress": 100, ...}
    
    # 2. 檢查佇列狀態
    response = await client.get(f"{self.base_url}/queue")
    queue_info = response.json()
    
    # 3. 檢查是否正在執行
    for item in queue_info.get("queue_running", []):
        if item[1] == prompt_id:
            return {"status": "running", "progress": 50, ...}
    
    # 4. 檢查是否在等待佇列
    for item in queue_info.get("queue_pending", []):
        if item[1] == prompt_id:
            return {"status": "pending", "progress": 0}
```

---

## 🚀 建議的增強功能

### 1. **獲取佇列統計資訊**

新增一個方法來獲取詳細的佇列資訊：

```python
async def get_queue_info(self) -> Dict[str, Any]:
    """
    獲取佇列詳細資訊
    
    Returns:
        {
            "running_count": int,
            "pending_count": int,
            "running_tasks": list,
            "pending_tasks": list,
            "position_in_queue": dict  # {prompt_id: position}
        }
    """
    try:
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(f"{self.base_url}/queue")
            response.raise_for_status()
            queue_info = response.json()
            
            running = queue_info.get("queue_running", [])
            pending = queue_info.get("queue_pending", [])
            
            # 建立任務位置映射
            position_map = {}
            for idx, item in enumerate(pending):
                prompt_id = item[1]
                position_map[prompt_id] = idx + 1  # 從 1 開始計數
            
            return {
                "running_count": len(running),
                "pending_count": len(pending),
                "running_tasks": [
                    {
                        "queue_number": item[0],
                        "prompt_id": item[1]
                    }
                    for item in running
                ],
                "pending_tasks": [
                    {
                        "queue_number": item[0],
                        "prompt_id": item[1],
                        "position": idx + 1
                    }
                    for idx, item in enumerate(pending)
                ],
                "position_in_queue": position_map
            }
            
    except Exception as e:
        logger.error(f"Failed to get queue info: {e}")
        return {
            "error": str(e)
        }
```

---

### 2. **新增 API 端點顯示佇列狀態**

在 `backend/app/main_simple.py` 中新增：

```python
@app.get("/api/queue", response_model=QueueInfoResponse)
async def get_queue_status():
    """
    獲取 ComfyUI 佇列狀態
    
    Returns:
        {
            "running_count": 1,
            "pending_count": 3,
            "running_tasks": [...],
            "pending_tasks": [...]
        }
    """
    comfyui_client = ComfyUIClient(settings.comfyui_url)
    queue_info = await comfyui_client.get_queue_info()
    return queue_info


@app.get("/api/status/{prompt_id}/position")
async def get_task_position(prompt_id: str):
    """
    獲取任務在佇列中的位置
    
    Returns:
        {
            "prompt_id": "abc-123",
            "status": "pending",
            "position": 2,
            "estimated_wait_time": 600  // 秒 (可選)
        }
    """
    comfyui_client = ComfyUIClient(settings.comfyui_url)
    queue_info = await comfyui_client.get_queue_info()
    
    # 檢查是否正在執行
    for task in queue_info["running_tasks"]:
        if task["prompt_id"] == prompt_id:
            return {
                "prompt_id": prompt_id,
                "status": "running",
                "position": 0
            }
    
    # 檢查是否在等待佇列
    for task in queue_info["pending_tasks"]:
        if task["prompt_id"] == prompt_id:
            return {
                "prompt_id": prompt_id,
                "status": "pending",
                "position": task["position"],
                "tasks_ahead": task["position"] - 1
            }
    
    # 檢查是否已完成
    history_response = await comfyui_client.get_result(prompt_id)
    if history_response["success"]:
        return {
            "prompt_id": prompt_id,
            "status": "completed",
            "position": -1
        }
    
    return {
        "prompt_id": prompt_id,
        "status": "not_found",
        "position": -1
    }
```

---

### 3. **前端顯示佇列資訊**

在 `frontend/test.html` 中新增顯示：

```html
<!-- 佇列資訊面板 -->
<div id="queueInfo" class="queue-info" style="display:none;">
    <h3>📊 佇列狀態</h3>
    <div class="queue-stats">
        <span class="stat">
            <strong>正在執行:</strong> 
            <span id="runningCount">0</span>
        </span>
        <span class="stat">
            <strong>等待中:</strong> 
            <span id="pendingCount">0</span>
        </span>
        <span class="stat">
            <strong>您的位置:</strong> 
            <span id="yourPosition">-</span>
        </span>
    </div>
</div>

<script>
// 定期更新佇列資訊
async function updateQueueInfo() {
    try {
        const response = await fetch('/api/queue');
        const data = await response.json();
        
        document.getElementById('runningCount').textContent = data.running_count;
        document.getElementById('pendingCount').textContent = data.pending_count;
        
        // 如果有當前任務，顯示位置
        if (currentPromptId) {
            const posResponse = await fetch(`/api/status/${currentPromptId}/position`);
            const posData = await posResponse.json();
            
            if (posData.status === 'pending') {
                document.getElementById('yourPosition').textContent = 
                    `第 ${posData.position} 位 (前面還有 ${posData.tasks_ahead} 個任務)`;
            } else if (posData.status === 'running') {
                document.getElementById('yourPosition').textContent = '正在執行';
            } else if (posData.status === 'completed') {
                document.getElementById('yourPosition').textContent = '已完成';
            }
        }
        
        document.getElementById('queueInfo').style.display = 'block';
        
    } catch (error) {
        console.error('Failed to update queue info:', error);
    }
}

// 每 5 秒更新一次
setInterval(updateQueueInfo, 5000);
</script>
```

---

## 📊 佇列資訊的實際用途

### 1. **使用者體驗優化**
- 顯示「前面還有 X 個任務」
- 預估等待時間
- 即時佇列位置更新

### 2. **系統監控**
- 偵測佇列積壓
- 追蹤系統負載
- 識別異常任務

### 3. **負載均衡**
- 決定是否接受新任務
- 自動擴展 worker
- 任務優先級調整

### 4. **錯誤偵測**
- 任務卡住偵測
- 自動重試機制
- 任務超時處理

---

## 🎯 實際應用範例

### 範例 1: 檢查任務狀態的完整流程

```python
async def get_comprehensive_task_status(prompt_id: str):
    """獲取任務的完整狀態資訊"""
    client = ComfyUIClient()
    
    # 1. 檢查歷史 (已完成?)
    history = await client.get_result(prompt_id)
    if history["success"]:
        return {
            "status": "completed",
            "progress": 100,
            "outputs": history["videos"]
        }
    
    # 2. 檢查佇列
    queue_info = await client.get_queue_info()
    
    # 檢查是否正在執行
    for task in queue_info["running_tasks"]:
        if task["prompt_id"] == prompt_id:
            return {
                "status": "running",
                "progress": 50,
                "queue_position": 0,
                "message": "正在生成影片..."
            }
    
    # 檢查是否在等待
    for task in queue_info["pending_tasks"]:
        if task["prompt_id"] == prompt_id:
            # 預估等待時間 (假設每個任務 8 分鐘)
            estimated_wait = (task["position"] - 1) * 8 * 60
            return {
                "status": "pending",
                "progress": 0,
                "queue_position": task["position"],
                "tasks_ahead": task["position"] - 1,
                "estimated_wait_seconds": estimated_wait,
                "message": f"佇列中第 {task['position']} 位，預計等待 {estimated_wait // 60} 分鐘"
            }
    
    # 3. 未找到
    return {
        "status": "not_found",
        "progress": 0,
        "message": "找不到此任務"
    }
```

### 範例 2: 佇列管理 (管理員功能)

```python
@app.post("/api/admin/queue/clear")
async def clear_pending_queue(admin_key: str = Header(...)):
    """清空等待佇列 (僅管理員)"""
    if admin_key != settings.admin_key:
        raise HTTPException(status_code=403, detail="Unauthorized")
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{settings.comfyui_url}/queue",
            json={"clear": True}
        )
        response.raise_for_status()
        return {"message": "Queue cleared", "result": response.json()}


@app.post("/api/admin/queue/cancel/{prompt_id}")
async def cancel_task(prompt_id: str, admin_key: str = Header(...)):
    """取消特定任務 (僅管理員)"""
    if admin_key != settings.admin_key:
        raise HTTPException(status_code=403, detail="Unauthorized")
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{settings.comfyui_url}/queue",
            json={"delete": [prompt_id]}
        )
        response.raise_for_status()
        return {"message": f"Task {prompt_id} cancelled", "result": response.json()}
```

---

## 📝 總結

### ✅ 目前已實作
- [x] 基本佇列狀態檢查 (`/queue`)
- [x] 任務歷史查詢 (`/history/{prompt_id}`)
- [x] 任務狀態判斷 (pending/running/completed)

### 🔄 建議增強
- [ ] 詳細的佇列資訊 API
- [ ] 佇列位置追蹤
- [ ] 預估等待時間
- [ ] 前端佇列顯示面板
- [ ] 管理員佇列管理功能

### 📊 API 完整度

| API 端點 | 功能 | 目前使用 |
|---------|------|---------|
| `GET /queue` | 獲取佇列狀態 | ✅ 是 |
| `GET /history` | 獲取所有歷史 | ❌ 否 |
| `GET /history/{id}` | 獲取特定歷史 | ✅ 是 |
| `POST /queue` | 管理佇列 | ❌ 否 |
| `POST /interrupt` | 中斷執行 | ❌ 否 |
| `WebSocket /ws` | 即時進度 | ✅ 是 |

---

**結論**: ComfyUI 提供了完整的 Queue API，目前的實作已經使用了核心功能。可以根據需求添加更多進階功能，如佇列位置顯示、預估等待時間等。

---

*文件更新: 2025-11-17*  
*ComfyUI API 文件: https://github.com/comfyanonymous/ComfyUI*



