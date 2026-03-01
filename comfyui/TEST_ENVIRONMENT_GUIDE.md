# 測試環境設置指南

## 📋 目標

建立一個完全獨立的測試環境，用於：
1. 測試新的 workflow 和 custom nodes
2. 測試 history 儲存功能的改進
3. 開發新功能而不影響生產環境

---

## 🏗️ 架構設計

### **環境對比**

| 項目 | 生產環境 | 測試環境 |
|------|---------|---------|
| **ComfyUI** | comfyui-nightly (8189) | comfyui-test (8190) |
| **Video Service** | video-service (8097) | video-service-test (8098) |
| **PostgreSQL** | ovi-postgres (5433) | test-postgres (5434) |
| **資料目錄** | `/comfyui_data` | `/comfyui_test` |
| **Models** | 17GB (實體) | 符號連結（共享） |
| **Output** | 2.9GB (實體) | 獨立 |

### **資料共享策略**

```
comfyui_data/                    comfyui_test/
├── models/ (17GB)      ←─────── models/ (符號連結)
├── custom_nodes/ (38個) ←─────── custom_nodes/ (符號連結)
├── ComfyUI/                     ComfyUI/ (複製)
│   ├── input/                   ├── input/ (獨立)
│   └── output/                  └── output/ (獨立)
```

**優點：**
- ✅ 節省空間（不重複 models 和 custom nodes）
- ✅ 測試環境可以使用所有現有模型
- ✅ output 獨立，不會混淆
- ✅ 可以安全測試新 nodes

---

## 🚀 快速開始

### **步驟 1: 設置 ComfyUI 測試環境**

```bash
cd /home/buck.hsu@SUNSYS/comfyui/comfyui-engine

# 給腳本執行權限
chmod +x setup-test-env.sh

# 執行設置腳本
./setup-test-env.sh
```

**腳本會自動：**
1. 建立測試資料目錄
2. 符號連結 models 和 custom_nodes
3. 複製 ComfyUI 核心程式
4. 啟動 comfyui-test 容器
5. 驗證服務狀態

**預期結果：**
```
✅ 測試環境設置完成！
ComfyUI 測試: http://localhost:8190
```

---

### **步驟 2: 啟動 Video Service 測試環境**

```bash
cd /home/buck.hsu@SUNSYS/comfyui/video-service

# 給腳本執行權限
chmod +x start-test-env.sh

# 執行啟動腳本
./start-test-env.sh
```

**預期結果：**
```
✅ 測試環境啟動完成！
Video API 測試: http://192.168.7.212:8098
測試資料庫: localhost:5434
```

---

## 🧪 測試 History 儲存功能

### **階段 1: 資料庫遷移（新增欄位）**

```bash
# 進入測試容器
docker exec -it video-service-test bash

# 創建遷移腳本
cd /app
alembic revision -m "add_video_filename_to_usage_log"

# 編輯遷移檔案（新增欄位）
# 然後執行遷移
alembic upgrade head

# 驗證欄位
psql -h test-postgres -U test_user -d test_db -c "\d usage_logs"
```

### **階段 2: 修改程式碼**

在測試環境中修改 `backend/app/main_simple.py`：

```python
# Line 672-683: 儲存影片檔案資訊
if progress["status"] == "completed":
    result = await comfyui_client.get_result(task_id)
    
    # ✨ 取得影片資訊
    video_filename = None
    video_subfolder = ""
    video_type = "output"
    
    if result.get("success") and result.get("videos"):
        first_video = result["videos"][0]
        video_filename = first_video.get("filename")
        video_subfolder = first_video.get("subfolder", "")
        video_type = first_video.get("type", "output")

    # 寫入資料庫
    new_log = UsageLog(
        # ... 現有欄位 ...
        video_filename=video_filename,      # ✨ 新增
        video_subfolder=video_subfolder,    # ✨ 新增
        video_type=video_type,              # ✨ 新增
    )
```

### **階段 3: 測試流程**

```bash
# 1. 提交測試任務
curl -X POST http://localhost:8098/api/v2/generate \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "image_file=@test.jpg" \
  -F "positive_prompt=test video"

# 2. 等待任務完成（約 2-5 分鐘）

# 3. 查詢歷史
curl http://localhost:8098/api/history \
  -H "Authorization: Bearer YOUR_TOKEN"

# 4. 重啟測試環境（模擬 ComfyUI restart）
docker restart comfyui-test
sleep 10

# 5. 再次查詢歷史（應該仍能看到影片）
curl http://localhost:8098/api/history \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## 🔍 監控與除錯

### **查看日誌**

```bash
# ComfyUI 測試環境
docker logs -f comfyui-test

# Video Service 測試環境
docker logs -f video-service-test

# 測試資料庫
docker logs -f test-postgres
```

### **檢查資料庫**

```bash
# 連接測試資料庫
docker exec -it test-postgres psql -U test_user -d test_db

# 查詢任務記錄
SELECT task_id, video_filename, status, created_at 
FROM usage_logs 
ORDER BY created_at DESC 
LIMIT 10;

# 檢查欄位
\d usage_logs
```

### **檢查檔案**

```bash
# 查看測試 output 目錄
ls -lh /home/buck.hsu@SUNSYS/comfyui_test/ComfyUI/output/

# 查看容器內的路徑
docker exec comfyui-test ls -lh /root/ComfyUI/output/
```

---

## 🛑 停止測試環境

### **停止服務但保留資料**

```bash
# 停止 Video Service
cd /home/buck.hsu@SUNSYS/comfyui/video-service
docker compose -f docker-compose.test.yml down

# 停止 ComfyUI
cd /home/buck.hsu@SUNSYS/comfyui/comfyui-engine
docker compose -f docker-compose.test.yml down
```

### **完全清理測試環境**

```bash
# 停止並刪除容器
docker compose -f docker-compose.test.yml down -v

# 刪除測試資料（小心！）
rm -rf /home/buck.hsu@SUNSYS/comfyui_test
rm -rf /home/buck.hsu@SUNSYS/comfyui/video-service/test_postgres_data
```

---

## ✅ 驗證清單

測試完成後的驗證：

- [ ] 測試任務可以正常提交
- [ ] 影片可以正常生成
- [ ] 資料庫正確儲存 `video_filename`
- [ ] 重啟 ComfyUI 後仍能查詢歷史
- [ ] 影片可以正常下載
- [ ] 測試與生產環境隔離（互不影響）

---

## 🚢 部署到生產環境

確認測試無誤後：

```bash
# 1. 停止生產服務（維護時段）
cd /home/buck.hsu@SUNSYS/comfyui/video-service
docker compose down

# 2. 備份生產資料庫
docker exec ovi-postgres pg_dump -U ovi_user ovi_db > backup_$(date +%Y%m%d).sql

# 3. 執行資料庫遷移
docker exec -it comfyui-video-service-ovi bash
alembic upgrade head

# 4. 重啟服務
docker compose up -d

# 5. 驗證服務
curl http://localhost:8097/health
```

---

## 📊 資源使用

| 項目 | 大小 | 說明 |
|------|------|------|
| comfyui_test (不含 models) | ~5GB | ComfyUI 核心 + output |
| test_postgres_data | ~100MB | 測試資料庫 |
| models (符號連結) | 0 | 共享生產環境 |
| **總額外空間** | **~5GB** | 可接受 |

---

## ⚠️ 注意事項

1. **Models 共享**
   - ✅ 測試環境可以使用所有現有模型
   - ⚠️ 如果生產環境正在下載新模型，測試環境也會看到

2. **Custom Nodes 共享**
   - ✅ 測試環境可以使用所有 custom nodes
   - ⚠️ 如果要測試新 node，建議先在測試環境安裝

3. **GPU 資源**
   - ⚠️ 測試和生產環境共享 GPU
   - ⚠️ 同時運行會降低效能

4. **Port 衝突**
   - ✅ 所有 port 都已分配不衝突
   - 8190: ComfyUI 測試
   - 8098: Video Service 測試
   - 5434: PostgreSQL 測試

---

## 🆘 常見問題

### **Q: 測試環境無法啟動？**
```bash
# 檢查 port 是否被佔用
netstat -tulpn | grep -E "8190|8098|5434"

# 檢查 Docker 網路
docker network inspect comfyui_data_comfyui_network
```

### **Q: 找不到 models？**
```bash
# 檢查符號連結
ls -la /home/buck.hsu@SUNSYS/comfyui_test/models

# 如果損壞，重新建立
rm /home/buck.hsu@SUNSYS/comfyui_test/models
ln -s /home/buck.hsu@SUNSYS/comfyui_data/models /home/buck.hsu@SUNSYS/comfyui_test/models
```

### **Q: 測試資料庫連接失敗？**
```bash
# 檢查容器狀態
docker ps | grep test-postgres

# 查看日誌
docker logs test-postgres

# 測試連接
psql -h localhost -p 5434 -U test_user -d test_db
```

---

## 📞 支援

如有問題，請查看：
1. Docker 日誌
2. 本文件的常見問題
3. 生產環境配置參考

---

**最後更新：** 2024-12-29
**維護者：** ComfyUI Video Service Team






