# 修復 ComfyUI 下載按鈕 Mixed Content 問題

## 問題描述
- ComfyUI 右下角的下載按鈕直接使用 `http://192.168.7.212:8189/view?...`
- 當透過 nginx（HTTPS）訪問時，瀏覽器會阻止這個 HTTP 請求（Mixed Content）
- 直接訪問 `http://192.168.7.212:8096` 時可以下載（因為都是 HTTP，沒有 Mixed Content）

## 解決方案

### 方案 1: 在 nginx 層面代理 ComfyUI 的 `/view` 請求（推薦）

在 nginx 配置中添加對 ComfyUI `/view` 端點的 HTTPS 代理：

```nginx
server {
    listen 443 ssl;
    server_name aiad.owgps.net;

    # SSL 配置...
    
    # 代理 ComfyUI 的 /view 端點（用於下載）
    location /comfyui/view {
        proxy_pass http://192.168.7.212:8189/view;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # 確保 Content-Disposition header 被正確傳遞
        proxy_pass_header Content-Disposition;
        proxy_pass_header Content-Type;
        
        # 增加超時時間（大文件下載）
        proxy_connect_timeout 300s;
        proxy_send_timeout 300s;
        proxy_read_timeout 300s;
    }
    
    # 其他代理配置...
}
```

然後需要修改 ComfyUI 的配置，讓它知道公開 URL 是 `https://aiad.owgps.net/comfyui`。

### 方案 2: 使用我們的 FastAPI 代理端點（更簡單）

如果 ComfyUI 可以配置，讓它的下載按鈕使用我們的 `/api/view` 端點：

1. **修改 ComfyUI 的配置**（如果支持）：
   - 設置 ComfyUI 的公開 URL 為 `https://aiad.owgps.net`
   - 讓 ComfyUI 知道 `/view` 請求應該發送到 `/api/view`

2. **或者，在 nginx 層面重寫 URL**：
   ```nginx
   # 將 ComfyUI 的 /view 請求重寫到我們的 FastAPI 代理
   location /comfyui/view {
       rewrite ^/comfyui/view(.*)$ /api/view$1 break;
       proxy_pass http://192.168.7.212:8096;
       proxy_set_header Host $host;
       proxy_set_header X-Real-IP $remote_addr;
       proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
       proxy_set_header X-Forwarded-Proto $scheme;
   }
   ```

### 方案 3: 讓 ComfyUI 使用 HTTPS（最徹底）

如果 ComfyUI 支持配置公開 URL，設置環境變數：

```bash
# 在 ComfyUI 的 docker-compose 或啟動腳本中
COMFYUI_PUBLIC_URL=https://aiad.owgps.net/comfyui
```

## 快速修復（臨時方案）

如果無法修改 nginx 配置，可以：

1. **使用瀏覽器擴展**：安裝允許 Mixed Content 的擴展（不推薦，安全性問題）

2. **修改瀏覽器設置**：在 Chrome 中允許特定站點的 Mixed Content（僅用於測試）

3. **使用我們的 FastAPI UI**：我們的 `test.html` 已經使用 `/api/view` 代理，不會有 Mixed Content 問題

## 檢查步驟

修復後，請檢查：

1. **Network 標籤**：
   - 點擊下載按鈕
   - 查看請求 URL 是否為 HTTPS
   - 查看 Response Headers 中的 `Content-Disposition`

2. **Console 標籤**：
   - 確認沒有 Mixed Content 錯誤
   - 確認沒有 CORS 錯誤

3. **實際下載**：
   - 點擊下載按鈕應該自動觸發下載
   - 不需要右鍵另存

## 推薦方案

**推薦使用方案 2**，因為：
1. 我們已經有 `/api/view` 代理端點
2. 不需要修改 ComfyUI 的配置
3. 只需要在 nginx 層面添加一個 rewrite 規則
4. 統一使用我們的代理，便於管理和調試



