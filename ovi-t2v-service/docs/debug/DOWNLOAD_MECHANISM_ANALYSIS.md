# 右鍵下載 vs 按鈕下載 - 機制分析

## 右鍵下載的運作機制

### 1. 瀏覽器行為
當您右鍵點擊影片並選擇「另存影片」時：

```
用戶操作: 右鍵 → 另存影片
    ↓
瀏覽器: 對當前元素的 src/href URL 發起 GET 請求
    ↓
請求特點:
  - 使用當前頁面的協議（HTTPS）
  - 使用當前頁面的域名
  - 相對路徑會自動解析為完整 URL
  - 瀏覽器會檢查 Response Headers
    ↓
Response Headers 檢查:
  - Content-Disposition: attachment → 下載
  - Content-Disposition: inline → 播放
  - 如果沒有 Content-Disposition，根據 Content-Type 決定
    ↓
結果: 文件下載到本地
```

### 2. 實際網路請求範例

**右鍵下載時的請求：**
```
GET https://aiad.owgps.net/comfyui/view?filename=video.mp4&type=output
Host: aiad.owgps.net
Referer: https://aiad.owgps.net/comfyui/
User-Agent: Mozilla/5.0...

Response:
HTTP/1.1 200 OK
Content-Type: video/mp4
Content-Disposition: filename="video.mp4"  (或 attachment; filename="video.mp4")
Content-Length: 12345678
...
```

**關鍵點：**
- ✅ 使用 HTTPS（與當前頁面一致）
- ✅ 使用相對路徑或當前域名
- ✅ 瀏覽器自動處理協議和域名

## 按鈕下載的運作機制

### 1. 常見實現方式

#### 方式 A: 直接連結（<a> 標籤）
```html
<a href="http://192.168.7.212:8189/view?filename=video.mp4" download>
  下載
</a>
```

**問題：**
- ❌ 硬編碼 HTTP URL → Mixed Content 錯誤
- ❌ 跨域問題（如果域名不同）

#### 方式 B: JavaScript 創建 <a> 標籤
```javascript
function downloadFile(url) {
    const link = document.createElement('a');
    link.href = url;  // 如果是 HTTP，會有 Mixed Content 問題
    link.download = 'video.mp4';
    link.click();
}
```

**問題：**
- ❌ 如果 URL 是 HTTP，瀏覽器會阻止
- ✅ 如果 URL 是相對路徑或 HTTPS，可以正常工作

#### 方式 C: Fetch API + Blob
```javascript
async function downloadFile(url) {
    const response = await fetch(url);  // 如果是 HTTP，會有 Mixed Content 問題
    const blob = await response.blob();
    const objectUrl = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = objectUrl;
    link.download = 'video.mp4';
    link.click();
    URL.revokeObjectURL(objectUrl);
}
```

**問題：**
- ❌ Fetch API 也會被 Mixed Content 政策阻止
- ✅ 但可以更好地控制下載過程

### 2. ComfyUI 下載按鈕可能的實現

ComfyUI 的下載按鈕可能使用：
```javascript
// 可能的實現（推測）
const downloadUrl = `http://192.168.7.212:8189/view?filename=${filename}&type=output`;
window.open(downloadUrl);  // 或使用 <a> 標籤
```

**這就是問題所在：**
- 硬編碼了 HTTP URL
- 透過 HTTPS 訪問時，瀏覽器會阻止

## 解決方案：讓按鈕下載使用和右鍵下載一樣的方式

### 方案 1: 使用相對路徑（最簡單）

**修改 ComfyUI 的下載按鈕代碼：**
```javascript
// 原本（有問題）
const downloadUrl = `http://192.168.7.212:8189/view?filename=${filename}&type=output`;

// 修改為（使用相對路徑）
const downloadUrl = `/comfyui/view?filename=${filename}&type=output`;
// 或
const downloadUrl = `./view?filename=${filename}&type=output`;
```

**優點：**
- ✅ 自動使用當前頁面的協議（HTTPS）
- ✅ 自動使用當前頁面的域名
- ✅ 和右鍵下載使用完全一樣的路徑

### 方案 2: 使用當前協議和域名（動態構建）

```javascript
// 動態構建 URL
const protocol = window.location.protocol;  // 'https:'
const hostname = window.location.hostname;  // 'aiad.owgps.net'
const downloadUrl = `${protocol}//${hostname}/comfyui/view?filename=${filename}&type=output`;
```

**優點：**
- ✅ 自動適應當前協議和域名
- ✅ 不需要硬編碼

### 方案 3: 使用我們的 FastAPI 代理（推薦）

如果 ComfyUI 的下載按鈕可以配置，讓它使用我們的 `/api/view` 代理：

```javascript
// 使用我們的代理端點
const downloadUrl = `/api/view?filename=${filename}&type=output`;
```

**優點：**
- ✅ 統一使用我們的代理
- ✅ 已經解決了 Mixed Content 問題
- ✅ 可以統一管理和調試

## 實際測試：比較兩種方式

### 測試 1: 右鍵下載
1. 右鍵點擊影片
2. 選擇「另存影片」
3. 查看 Network 標籤：
   - 請求 URL: `https://aiad.owgps.net/comfyui/view?...`
   - 協議: HTTPS ✅
   - 狀態: 200 OK ✅

### 測試 2: 按鈕下載（當前）
1. 點擊下載按鈕
2. 查看 Network 標籤：
   - 請求 URL: `http://192.168.7.212:8189/view?...`
   - 協議: HTTP ❌
   - 狀態: (blocked) Mixed Content ❌

### 測試 3: 按鈕下載（修復後）
1. 點擊下載按鈕
2. 查看 Network 標籤：
   - 請求 URL: `https://aiad.owgps.net/comfyui/view?...`
   - 協議: HTTPS ✅
   - 狀態: 200 OK ✅

## 實現建議

### 如果 ComfyUI 可以修改：

**選項 A: 修改 ComfyUI 源碼**
找到下載按鈕的 JavaScript 代碼，將硬編碼的 URL 改為相對路徑。

**選項 B: 使用環境變數或配置**
如果 ComfyUI 支持配置公開 URL，設置：
```bash
COMFYUI_PUBLIC_URL=https://aiad.owgps.net/comfyui
```

### 如果 ComfyUI 無法修改：

**選項 C: 在 nginx 層面處理**
在 nginx 配置中添加：
```nginx
# 將 ComfyUI 的 /view 請求也透過 HTTPS 代理
location /comfyui/view {
    proxy_pass http://192.168.7.212:8189/view;
    # ... 其他配置
}
```

然後確保 ComfyUI 知道它的公開 URL 是 `https://aiad.owgps.net/comfyui`。

## 總結

| 方式 | 協議 | 路徑 | 狀態 |
|------|------|------|------|
| 右鍵下載 | HTTPS | 相對路徑 | ✅ 正常 |
| 按鈕下載（當前） | HTTP | 絕對路徑 | ❌ Mixed Content |
| 按鈕下載（修復後） | HTTPS | 相對路徑 | ✅ 正常 |

**關鍵差異：**
- 右鍵下載：使用當前頁面的協議和域名（自動）
- 按鈕下載（當前）：硬編碼 HTTP URL
- 按鈕下載（修復後）：使用相對路徑或動態構建 URL

**解決方案：**
讓按鈕下載使用和右鍵下載一樣的方式 → 使用相對路徑或當前協議/域名構建 URL。



