# ComfyUI 下載按鈕 Debug 指南

## 問題描述
- 直接訪問 `192.168.7.212:8096` 時，右下角下載按鈕可以正常使用
- 透過 nginx 代理訪問時，下載按鈕沒有反應，只能右鍵另存

## Debug 步驟

### 1. 開啟瀏覽器開發者工具
- 按 `F12` 或 `Ctrl+Shift+I` (Windows/Linux)
- 或 `Cmd+Option+I` (Mac)
- 或右鍵頁面 → 選擇「檢查」

### 2. 檢查 Console 錯誤訊息
1. 切換到 **Console** 標籤
2. 點擊 ComfyUI 右下角的下載按鈕
3. 查看是否有紅色錯誤訊息
4. **重點檢查**：
   - CORS 錯誤（Cross-Origin）
   - Mixed Content 錯誤（HTTPS/HTTP）
   - 404/403 錯誤
   - JavaScript 執行錯誤

### 3. 檢查 Network 請求
1. 切換到 **Network** 標籤
2. 清空現有記錄（點擊 🚫 圖示）
3. 點擊下載按鈕
4. 查看是否有新的請求產生
5. **重點檢查**：
   - 請求的 URL 是什麼？
   - 請求的狀態碼（200, 404, 403, 500 等）
   - 請求的 Headers（特別是 `Content-Disposition`）
   - 響應的 Headers

### 4. 檢查下載按鈕的 JavaScript 代碼
1. 切換到 **Elements** 標籤
2. 使用選擇工具（左上角游標圖示）點擊下載按鈕
3. 查看按鈕的 HTML 結構
4. 檢查按鈕的 `onclick` 事件或相關的 JavaScript 綁定
5. 切換到 **Sources** 標籤查看相關的 JavaScript 文件

### 5. 比較兩種訪問方式的差異

#### 直接訪問（192.168.7.212:8096）
1. 開啟開發者工具
2. 點擊下載按鈕
3. 記錄：
   - Console 訊息
   - Network 請求 URL
   - 請求 Headers
   - 響應 Headers（特別是 `Content-Disposition`）

#### 透過 nginx 訪問
1. 開啟開發者工具
2. 點擊下載按鈕
3. 記錄相同的資訊
4. **對比差異**

## 常見問題和檢查點

### 問題 1: Content-Disposition Header 缺失或錯誤
**檢查方法**：
- Network 標籤 → 點擊下載請求 → Headers → Response Headers
- 查看是否有 `Content-Disposition: attachment; filename="..."`

**可能原因**：
- nginx 可能移除了這個 header
- FastAPI 代理沒有正確轉發這個 header

### 問題 2: CORS 問題
**檢查方法**：
- Console 標籤查看是否有 CORS 錯誤
- Network 標籤查看響應 Headers 中的 `Access-Control-Allow-*`

**錯誤訊息範例**：
```
Access to fetch at '...' from origin '...' has been blocked by CORS policy
```

### 問題 3: Mixed Content（混合內容）
**檢查方法**：
- Console 標籤查看是否有 Mixed Content 警告
- Network 標籤查看請求的協議（http vs https）

**錯誤訊息範例**：
```
Mixed Content: The page at 'https://...' was loaded over HTTPS, but requested an insecure element 'http://...'
```

### 問題 4: JavaScript 執行錯誤
**檢查方法**：
- Console 標籤查看 JavaScript 錯誤
- 查看錯誤的堆疊追蹤（stack trace）

### 問題 5: 下載按鈕的 URL 構建問題
**檢查方法**：
- Elements 標籤查看按鈕的 HTML
- Console 標籤執行：檢查按鈕的點擊事件處理函數
- Network 標籤查看實際發送的請求 URL

## 具體檢查步驟（建議順序）

### Step 1: 檢查 Console
```javascript
// 在 Console 中執行，查看是否有錯誤
console.log("檢查下載按鈕...");
```

### Step 2: 檢查下載按鈕元素
```javascript
// 在 Console 中執行，找到下載按鈕
// 這需要根據 ComfyUI 的實際 HTML 結構調整
const downloadBtn = document.querySelector('[下載按鈕的選擇器]');
console.log("下載按鈕:", downloadBtn);
console.log("點擊事件:", downloadBtn.onclick);
```

### Step 3: 監聽點擊事件
```javascript
// 在 Console 中執行，監聽下載按鈕的點擊
const downloadBtn = document.querySelector('[下載按鈕的選擇器]');
downloadBtn.addEventListener('click', function(e) {
    console.log("下載按鈕被點擊!", e);
    console.log("目標 URL:", e.target.href || e.target.dataset.url);
});
```

### Step 4: 檢查 Network 請求
1. 開啟 Network 標籤
2. 過濾器選擇 "XHR" 或 "Fetch"
3. 點擊下載按鈕
4. 查看產生的請求

### Step 5: 手動測試下載 URL
```javascript
// 在 Console 中執行，手動觸發下載
// 替換為實際的下載 URL
const downloadUrl = "/api/view?filename=xxx.mp4&type=output";
const link = document.createElement('a');
link.href = downloadUrl;
link.download = "test.mp4";
link.click();
```

## 需要收集的資訊

請在兩種情況下（直接訪問 vs nginx 代理）收集以下資訊：

1. **Console 錯誤訊息**（截圖或複製文字）
2. **Network 請求詳情**：
   - 請求 URL
   - 請求方法（GET/POST）
   - 狀態碼
   - Request Headers
   - Response Headers（特別是 `Content-Disposition`）
3. **下載按鈕的 HTML 結構**（Elements 標籤中選中按鈕後的 HTML）
4. **相關的 JavaScript 文件**（如果有錯誤，查看 Sources 標籤）

## 快速檢查清單

- [ ] Console 是否有錯誤？
- [ ] Network 是否有下載請求產生？
- [ ] 請求的狀態碼是什麼？
- [ ] Response Headers 中是否有 `Content-Disposition`？
- [ ] `Content-Disposition` 的值是什麼？（`inline` 還是 `attachment`？）
- [ ] 直接訪問和 nginx 代理的請求 URL 是否相同？
- [ ] 直接訪問和 nginx 代理的 Response Headers 是否有差異？

## 預期結果

正常的下載應該：
1. 點擊按鈕後，Network 標籤會出現一個新的請求
2. 請求的 Response Headers 應該包含：`Content-Disposition: attachment; filename="xxx.mp4"`
3. 瀏覽器應該自動下載文件，而不是在頁面中播放

如果 `Content-Disposition` 是 `inline`，瀏覽器會嘗試播放而不是下載。



