# 專案交接檢查清單

本文檔提供完整的檢查清單，確保專案可以順利交接給其他開發者。

## 📋 Git 提交前檢查

### 必須完成項目

- [ ] 所有 `.env` 檔案已從 git 中移除
- [ ] `.gitignore` 已正確設定
- [ ] 所有硬編碼的路徑已改為環境變數
- [ ] 所有硬編碼的 IP 已改為環境變數或通用預設值
- [ ] 敏感資訊（密碼、secrets）已移除
- [ ] 測試資料和臨時檔案已清理

### 文檔完整性

- [ ] 主 README.md 已創建並完整
- [ ] comfyui-engine/README.md 已創建
- [ ] comfyui-video-service/README.md 已創建
- [ ] DEPLOYMENT.md 部署指南已創建
- [ ] 所有 .env.example 檔案已更新

### 配置檔案

- [ ] docker-compose.yml 已更新（dev 環境）
- [ ] docker-compose.prod.yml 已更新（prod 環境）
- [ ] Dockerfile 已優化
- [ ] .dockerignore 已創建

## 🔧 環境變數檢查

### comfyui-engine/.env.example

必須包含：
- [ ] `COMFYUI_PROD_DIR`
- [ ] `COMFYUI_DEV_DIR`

### comfyui-video-service/.env.example

必須包含：
- [ ] `COMFYUI_DATA_DIR` (dev)
- [ ] `COMFYUI_PROD_DATA_DIR` (prod)
- [ ] `COMFYUI_PUBLIC_URL`
- [ ] `KEYCLOAK_CLIENT_SECRET`

## 📁 目錄結構檢查

### 必須存在的檔案

```
專案根目錄/
├── README.md ✓
├── DEPLOYMENT.md ✓
├── CHECKLIST.md ✓
├── comfyui/
│   └── comfyui-engine/
│       ├── Dockerfile ✓
│       ├── Dockerfile.dev ✓
│       ├── docker-compose.yml ✓
│       ├── .env.example ✓
│       ├── .gitignore ✓
│       ├── .dockerignore ✓
│       └── README.md ✓
└── comfyui-video-service/
    ├── Dockerfile ✓
    ├── docker-compose.yml ✓
    ├── docker-compose.prod.yml ✓
    ├── .env.example ✓
    ├── .gitignore ✓
    ├── .dockerignore ✓
    └── README.md ✓
```

### 不應納入 git 的目錄/檔案

- [ ] `comfyui_dev/` (資料目錄)
- [ ] `comfyui_prod/` (資料目錄)
- [ ] `.env` (環境變數)
- [ ] `postgres_data/`
- [ ] `keycloak_data/`
- [ ] `__pycache__/`
- [ ] `*.log`

## 🚀 部署前驗證

### 本地測試

- [ ] Dev 環境可以正常啟動
- [ ] Prod 環境可以正常啟動
- [ ] Dev 和 Prod 環境互相隔離（不共享任務隊列）
- [ ] 可以成功提交 Animate Dance 任務
- [ ] 可以成功提交 Human Dance 任務
- [ ] Queue Status 自動更新正常
- [ ] 前端 UI 正常顯示

### Docker 檢查

- [ ] 所有 Docker images 可以成功 build
- [ ] 所有 containers 可以正常啟動
- [ ] Network 配置正確
- [ ] Volume 掛載正確
- [ ] GPU 可以正常使用

### 文檔驗證

- [ ] 按照 DEPLOYMENT.md 可以成功部署
- [ ] 所有 README 中的指令可以執行
- [ ] 環境變數範例完整且正確

## 📦 Models 和資料準備

### 必要的 Models（需另外準備）

提供 models 清單或下載連結：
- [ ] Checkpoints
- [ ] VAE
- [ ] LoRA
- [ ] ControlNet
- [ ] 其他必要 models

### Custom Nodes

列出必要的 custom nodes：
- [ ] ComfyUI-Manager
- [ ] ComfyUI-AnimateDiff-Evolved
- [ ] ComfyUI-WanVideoWrapper
- [ ] ComfyUI-Ovi
- [ ] SteadyDancer
- [ ] 其他必要 nodes

## 🔐 安全性檢查

- [ ] 預設密碼已移除或標註需修改
- [ ] API keys 和 secrets 已移除
- [ ] 敏感 IP 和 domain 已改為變數
- [ ] Database 連線字串使用環境變數
- [ ] Keycloak client secret 使用環境變數

## 📝 交接資訊

### 需要提供給接手者的資訊

- [ ] 伺服器規格需求
- [ ] GPU 型號和驅動版本
- [ ] 預估的磁碟空間需求
- [ ] Models 下載連結或來源
- [ ] Keycloak 設定步驟
- [ ] Database 初始化步驟

### 已知問題和限制

記錄任何已知的問題：
- [ ] 效能瓶頸
- [ ] 相容性問題
- [ ] 待修復的 bugs
- [ ] 功能限制

## 🎯 最終檢查

### Git 提交前

```bash
# 檢查 git status
git status

# 確認沒有敏感資訊
git diff

# 檢查 .gitignore 是否生效
git ls-files --others --ignored --exclude-standard
```

### 測試部署

在乾淨的環境中測試：
- [ ] Clone 專案到新目錄
- [ ] 按照 DEPLOYMENT.md 部署
- [ ] 驗證所有功能正常
- [ ] 記錄遇到的問題並更新文檔

## ✅ 完成確認

當所有項目都完成後：

- [ ] 所有檢查項目已完成
- [ ] 文檔已審閱並更新
- [ ] 測試部署成功
- [ ] 準備好交接

---

**檢查日期**: ___________

**檢查人員**: ___________

**備註**:
