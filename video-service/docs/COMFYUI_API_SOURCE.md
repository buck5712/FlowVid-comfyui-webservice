# ComfyUI API 來源和配置說明

## API 來源架構

### 1. 配置層級（從上到下）

```
docker-compose.yml (環境變數)
    ↓
backend/app/config.py (Settings 類)
    ↓
backend/app/main_simple.py (初始化客戶端)
    ↓
backend/services/comfyui_client.py (實際 API 調用)
```

### 2. 配置文件位置

#### A. `backend/app/config.py`
```python
class Settings(BaseSettings):
    comfyui_url: str = "http://localhost:8189"  # 默認值（會被環境變數覆蓋）
    comfyui_public_url: str = "http://192.168.7.212:8189"  # 外部訪問URL
    comfyui_ws_url: str = "ws://192.168.7.212:8189/ws"  # WebSocket URL
```

#### B. `docker-compose.yml`
```yaml
environment:
  - COMFYUI_URL=http://comfyui-nightly:8188  # 實際使用的 URL（container 內部）
  - COMFYUI_PUBLIC_URL=http://192.168.7.212:8189  # 外部訪問 URL
```

**重要**：環境變數會覆蓋 `config.py` 中的默認值。

### 3. API 客戶端實現

#### `backend/services/comfyui_client.py`

這是封裝所有 ComfyUI API 調用的客戶端類：

```python
class ComfyUIClient:
    def __init__(self, base_url: str = "http://localhost:8189"):
        self.base_url = base_url.rstrip('/')
        self.ws_url = base_url.replace('http://', 'ws://')...
```

**主要方法**：
- `submit_workflow()` - 提交 workflow (`POST /prompt`)
- `check_progress()` - 檢查進度 (`GET /history/{prompt_id}`, `GET /queue`)
- `get_result()` - 獲取結果 (`GET /history/{prompt_id}`)
- `get_all_history()` - 獲取所有歷史 (`GET /history`)
- `get_queue_info()` - 獲取隊列信息 (`GET /queue`)
- `get_view_url()` - 構建文件訪問 URL (`/view?...`)
- `monitor_progress_ws()` - WebSocket 監控進度 (`/ws`)

### 4. 在主應用中使用

#### `backend/app/main_simple.py`

```python
from backend.app.config import settings
from backend.services.comfyui_client import ComfyUIClient

# 初始化客戶端（使用配置中的 URL）
comfyui_client = ComfyUIClient(base_url=settings.comfyui_url)
```

## 實際使用的 ComfyUI API 端點

### 1. 提交任務
```
POST http://comfyui-nightly:8188/prompt
Body: {
    "prompt": {...workflow...},
    "client_id": "..."
}
```

### 2. 獲取歷史記錄
```
GET http://comfyui-nightly:8188/history
GET http://comfyui-nightly:8188/history/{prompt_id}
```

### 3. 獲取隊列信息
```
GET http://comfyui-nightly:8188/queue
```

### 4. 訪問文件（通過代理）
```
GET http://comfyui-nightly:8188/view?filename=xxx&type=output
```

### 5. WebSocket 監控
```
WS ws://comfyui-nightly:8188/ws?clientId=...
```

## 如何調整配置

### 方法 1: 修改環境變數（推薦）

在 `docker-compose.yml` 中修改：
```yaml
environment:
  - COMFYUI_URL=http://新的地址:端口
```

然後重啟服務：
```bash
docker compose down
docker compose up -d --build
```

### 方法 2: 修改配置文件

在 `backend/app/config.py` 中修改默認值：
```python
comfyui_url: str = "http://新的地址:端口"
```

**注意**：如果設置了環境變數，環境變數會優先。

### 方法 3: 使用 .env 文件

創建 `.env` 文件：
```
COMFYUI_URL=http://新的地址:端口
```

## 如何調整 API 調用邏輯

### 修改 API 客戶端行為

編輯 `backend/services/comfyui_client.py`：

1. **修改超時時間**：
```python
self.timeout = httpx.Timeout(600.0, connect=10.0)  # 改為 10 分鐘
```

2. **修改請求頭**：
```python
async with httpx.AsyncClient(timeout=self.timeout) as client:
    response = await client.post(
        f"{self.base_url}/prompt",
        json={...},
        headers={"Custom-Header": "value"}  # 添加自定義頭
    )
```

3. **修改重試邏輯**：
```python
# 在方法中添加重試
for attempt in range(3):
    try:
        response = await client.post(...)
        break
    except Exception as e:
        if attempt == 2:
            raise
        await asyncio.sleep(1)
```

4. **修改結果解析邏輯**：
```python
# 在 get_result() 方法中修改節點 ID
target_node = "67"  # 改為其他節點 ID
```

## 當前配置總結

| 配置項 | 默認值 | 實際值（container 內） | 說明 |
|--------|--------|----------------------|------|
| `comfyui_url` | `http://localhost:8189` | `http://comfyui-nightly:8188` | 內部 API 調用 |
| `comfyui_public_url` | `http://192.168.7.212:8189` | `http://192.168.7.212:8189` | 外部訪問 |
| `comfyui_ws_url` | `ws://192.168.7.212:8189/ws` | `ws://comfyui-nightly:8188/ws` | WebSocket |

## 常見調整場景

### 場景 1: 更改 ComfyUI 服務地址
```yaml
# docker-compose.yml
environment:
  - COMFYUI_URL=http://新的容器名:端口
```

### 場景 2: 添加認證
```python
# comfyui_client.py
async with httpx.AsyncClient(timeout=self.timeout) as client:
    response = await client.post(
        f"{self.base_url}/prompt",
        json={...},
        headers={"Authorization": "Bearer token"}
    )
```

### 場景 3: 修改超時時間
```python
# comfyui_client.py
self.timeout = httpx.Timeout(600.0, connect=10.0)  # 10 分鐘
```

### 場景 4: 修改結果提取邏輯
```python
# comfyui_client.py - get_result() 方法
target_node = "67"  # 改為其他節點 ID，或支持多個節點
```

## 檢查當前配置

```bash
# 查看 container 內的環境變數
docker exec comfyui-video-service env | grep COMFYUI

# 查看實際使用的配置
docker exec comfyui-video-service python -c "from backend.app.config import settings; print('comfyui_url:', settings.comfyui_url)"
```



