# ⚠️ 路徑修正說明

## 發現的問題

在規劃測試環境時，發現了路徑結構的重要差異：

### **Git Repository 結構 vs 實際資料位置**

```
/home/buck.hsu@SUNSYS/
├── comfyui/                          ← Git Monorepo（配置檔案）
│   ├── comfyui-engine/
│   │   ├── docker-compose.yml
│   │   ├── Dockerfile.nightly
│   │   └── Dockerfile.dev
│   ├── video-service/
│   │   ├── backend/
│   │   └── docker-compose.yml
│   └── README.md
│
└── comfyui_data/                     ← 實際的 ComfyUI 資料（17GB+）
    ├── ComfyUI/
    │   ├── input/
    │   └── output/
    ├── custom_nodes/ (38 個)
    ├── models/ (17GB)
    └── ... (所有實際運作的檔案)
```

### **Docker 實際掛載**

```bash
comfyui-nightly 容器：
  Source: /home/buck.hsu@SUNSYS/comfyui_data  ← 實際資料位置
  Mount:  /root (容器內)

NOT: /home/buck.hsu@SUNSYS/comfyui/comfyui-engine
```

---

## ✅ 修正後的測試環境路徑

### **測試資料目錄**

```
/home/buck.hsu@SUNSYS/
├── comfyui_data/           ← 生產環境資料（不動）
└── comfyui_data_test/      ← 測試環境資料（新建）
    ├── ComfyUI/
    ├── custom_nodes/ → /home/buck.hsu@SUNSYS/comfyui_data/custom_nodes (符號連結)
    ├── models/ → /home/buck.hsu@SUNSYS/comfyui_data/models (符號連結)
    └── ...
```

### **修正後的掛載配置**

```yaml
# docker-compose.test.yml (已修正)
comfyui-test:
  volumes:
    - /home/buck.hsu@SUNSYS/comfyui_data_test:/root  ✅ 正確
    
video-service-test:
  volumes:
    - /home/buck.hsu@SUNSYS/comfyui_data_test/ComfyUI/input:/app/comfyui_input:rw  ✅ 正確
    - /home/buck.hsu@SUNSYS/comfyui_data_test/ComfyUI/output:/app/comfyui_output:ro  ✅ 正確
```

---

## 📝 已修正的檔案

✅ `comfyui-engine/setup-test-env.sh` - 測試目錄改為 `/comfyui_data_test`
✅ `comfyui-engine/docker-compose.test.yml` - 掛載路徑修正
✅ `video-service/docker-compose.test.yml` - 掛載路徑修正

---

## 🎯 正確的理解

### **Monorepo 的用途**

`/home/buck.hsu@SUNSYS/comfyui/` 這個 Git repository 只儲存：
- ✅ Docker 配置檔案
- ✅ 部署腳本
- ✅ 服務程式碼 (video-service)
- ✅ 文件

### **實際資料的位置**

`/home/buck.hsu@SUNSYS/comfyui_data/` 才是真正的資料目錄：
- ✅ ComfyUI 程式本體
- ✅ Models (17GB)
- ✅ Custom Nodes (38 個)
- ✅ Input/Output 檔案
- ✅ 所有執行時資料

---

## ✅ 現在可以正確執行

```bash
cd /home/buck.hsu@SUNSYS/comfyui/comfyui-engine
./setup-test-env.sh
```

腳本會正確建立：
- `/home/buck.hsu@SUNSYS/comfyui_data_test/` 測試目錄
- 符號連結到 `/home/buck.hsu@SUNSYS/comfyui_data/models`
- 符號連結到 `/home/buck.hsu@SUNSYS/comfyui_data/custom_nodes`

---

**最後更新：** 2024-12-29 (路徑修正)






