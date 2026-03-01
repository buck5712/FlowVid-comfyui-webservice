# 測試環境規劃總結

## 🎯 規劃目標

您的需求：
1. ✅ 複製 `comfyui-nightly` 環境用於開發測試
2. ✅ 測試新的 workflow 和 custom nodes
3. ✅ 測試 history 儲存功能改進
4. ✅ 不影響線上生產環境（Port 8189, 8097）
5. ✅ `comfyui-dev` 與 `comfyui-nightly` 環境不同，需要隔開

---

## ✅ 解決方案：獨立測試環境

### **環境隔離策略**

```
┌──────────────────────────────────────────────────────────┐
│                    生產環境 (不動)                         │
├──────────────────────────────────────────────────────────┤
│ comfyui-nightly  (8189) → video-service (8097)          │
│ comfyui-dev      (8188) → video-service (8096)          │
│ ovi-postgres     (5433)                                  │
└──────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────┐
│                  測試環境 (新建)                           │
├──────────────────────────────────────────────────────────┤
│ comfyui-test     (8190) → video-service-test (8098)     │
│ test-postgres    (5434)                                  │
└──────────────────────────────────────────────────────────┘
```

### **關鍵設計決策**

1. **複製 nightly 而非 dev**
   - ✅ 與生產環境一致
   - ✅ 套件版本相同
   - ✅ 測試結果可靠

2. **資料共享策略**
   - Models: 符號連結（節省 17GB 空間）
   - Custom Nodes: 符號連結（共享 38 個 nodes）
   - ComfyUI 核心: 複製（可以修改）
   - Output: 獨立（不混淆）

3. **完全隔離**
   - 獨立的 Port
   - 獨立的資料庫
   - 獨立的 output 目錄
   - 共享 Docker 網路

---

## 📁 已創建的檔案

### **1. Docker Compose 配置**

✅ `/home/buck.hsu@SUNSYS/comfyui/comfyui-engine/docker-compose.test.yml`
- ComfyUI 測試容器配置
- Port: 8190
- 掛載: `/comfyui_test`

✅ `/home/buck.hsu@SUNSYS/comfyui/video-service/docker-compose.test.yml`
- Video Service 測試容器配置
- Port: 8098
- 測試資料庫: test-postgres (5434)

### **2. 自動化腳本**

✅ `/home/buck.hsu@SUNSYS/comfyui/comfyui-engine/setup-test-env.sh`
- 自動建立測試環境
- 符號連結設置
- ComfyUI 測試容器啟動

✅ `/home/buck.hsu@SUNSYS/comfyui/video-service/start-test-env.sh`
- Video Service 測試環境啟動
- 健康檢查
- 連接驗證

### **3. 文件**

✅ `/home/buck.hsu@SUNSYS/comfyui/TEST_ENVIRONMENT_GUIDE.md`
- 完整設置指南
- 測試流程
- 除錯方法
- 常見問題

---

## 🚀 立即開始

### **命令摘要**

```bash
# 1. 設置 ComfyUI 測試環境
cd /home/buck.hsu@SUNSYS/comfyui/comfyui-engine
chmod +x setup-test-env.sh
./setup-test-env.sh

# 2. 啟動 Video Service 測試環境
cd /home/buck.hsu@SUNSYS/comfyui/video-service
chmod +x start-test-env.sh
./start-test-env.sh

# 3. 驗證服務
curl http://localhost:8190/system_stats  # ComfyUI
curl http://localhost:8098/health        # Video Service
```

---

## 🧪 測試 History 功能的步驟

### **步驟 1: 資料庫遷移**

```bash
# 進入測試容器
docker exec -it video-service-test bash

# 創建遷移
cd /app
alembic revision -m "add_video_filename"

# 編輯遷移檔案，新增欄位：
# - video_filename
# - video_subfolder  
# - video_type

# 執行遷移
alembic upgrade head
```

### **步驟 2: 修改程式碼**

修改 `backend/app/main_simple.py` Line 655-683：
- 取得 `result["videos"][0]` 的檔案資訊
- 儲存到資料庫 `UsageLog`

### **步驟 3: 測試**

1. 提交測試任務
2. 等待完成
3. 查詢歷史（應該看到影片）
4. 重啟 ComfyUI 測試容器
5. 再次查詢歷史（應該仍能看到影片）✅

---

## 💰 資源成本

| 項目 | 大小 | 說明 |
|------|------|------|
| 額外硬碟空間 | ~5GB | ComfyUI 核心 + output |
| GPU 資源 | 共享 | 與生產環境共享 GPU |
| 記憶體 | ~4GB | 測試容器額外記憶體 |

---

## ⚠️ 重要注意事項

### **1. GPU 資源共享**
- 測試和生產環境會共享 GPU
- 建議：在非高峰時段執行測試
- 或：設置 GPU 限制

### **2. Models 和 Custom Nodes 共享**
- 優點：節省空間，立即可用
- 注意：生產環境安裝新 node，測試環境也會看到

### **3. Port 分配**
| 服務 | 生產 | 測試 | 狀態 |
|------|------|------|------|
| ComfyUI | 8189 | 8190 | ✅ 不衝突 |
| Video API | 8097 | 8098 | ✅ 不衝突 |
| PostgreSQL | 5433 | 5434 | ✅ 不衝突 |

### **4. 測試完成後**
- 停止測試環境釋放資源
- 保留測試資料供未來使用
- 或完全清理節省空間

---

## 🎓 下一步行動

### **立即執行（今天）**
1. ✅ 執行 `setup-test-env.sh` 建立測試環境
2. ✅ 驗證 ComfyUI 測試環境正常運作
3. ✅ 執行 `start-test-env.sh` 啟動 Video Service
4. ✅ 提交一個測試任務驗證流程

### **開發測試（本週）**
1. 📝 實作資料庫遷移腳本
2. 💻 修改程式碼儲存影片檔案資訊
3. 🧪 測試 ComfyUI restart 場景
4. ✅ 確認 history 功能正常

### **部署生產（下週）**
1. 📋 準備部署計畫
2. 🔄 安排維護時段
3. 💾 備份生產資料庫
4. 🚀 執行生產環境遷移

---

## 📊 優勢總結

✅ **完全隔離**
- 測試不影響生產
- 獨立的資料庫和 output
- 可以安全實驗

✅ **資源優化**
- 共享 models (節省 17GB)
- 共享 custom nodes
- 總額外空間 < 5GB

✅ **易於維護**
- 自動化腳本設置
- 清晰的文件說明
- 簡單的啟停流程

✅ **與生產一致**
- 複製 nightly 環境
- 相同的套件版本
- 測試結果可信

---

## 🆘 需要協助？

參考文件：
1. `TEST_ENVIRONMENT_GUIDE.md` - 完整指南
2. Docker logs - 查看容器日誌
3. 本文件 - 快速參考

---

**準備好開始了嗎？**

```bash
cd /home/buck.hsu@SUNSYS/comfyui/comfyui-engine
./setup-test-env.sh
```

🎉 **Let's go!**






