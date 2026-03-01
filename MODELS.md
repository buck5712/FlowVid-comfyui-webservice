# Models 和 Custom Nodes 清單

本文檔列出專案所需的 AI Models 和 Custom Nodes。

## ⚠️ 重要說明

- **Models 檔案不包含在 git 中**（檔案過大）
- 部署時需要手動下載 models 到對應目錄
- Custom nodes 已包含在 git 中，但可能需要安裝額外的 Python 依賴

## 📦 Models 目錄結構

```
comfyui_dev/
├── ComfyUI/models/          # ComfyUI 標準 models 目錄
│   ├── checkpoints/         # 主要模型檔案
│   ├── vae/                 # VAE 模型
│   ├── loras/               # LoRA 模型
│   ├── controlnet/          # ControlNet 模型
│   ├── clip/                # CLIP 模型
│   ├── clip_vision/         # CLIP Vision 模型
│   ├── unet/                # UNet 模型
│   └── ...                  # 其他模型類型
└── models/                  # 額外的 models 目錄
    └── ...

comfyui_prod/
├── ComfyUI/models/          # 與 dev 共享（透過 docker volume）
└── models/                  # 與 dev 共享
```

## 🎯 必要的 Models

### Checkpoints

放置位置：`comfyui_dev/ComfyUI/models/checkpoints/`

| Model 名稱 | 用途 | 大小 | 下載連結 |
|-----------|------|------|---------|
| 待補充 | Animate Dance | ~GB | 待補充 |
| 待補充 | Human Dance | ~GB | 待補充 |

### VAE

放置位置：`comfyui_dev/ComfyUI/models/vae/`

| Model 名稱 | 用途 | 大小 | 下載連結 |
|-----------|------|------|---------|
| 待補充 | VAE 解碼 | ~GB | 待補充 |

### LoRA

放置位置：`comfyui_dev/ComfyUI/models/loras/`

| Model 名稱 | 用途 | 大小 | 下載連結 |
|-----------|------|------|---------|
| lightx2v_I2V_14B_480p_cfg_step_distill_rank256_bf16 | Animate Dance | ~GB | 待補充 |
| 待補充 | Human Dance | ~GB | 待補充 |

### ControlNet

放置位置：`comfyui_dev/ComfyUI/models/controlnet/`

| Model 名稱 | 用途 | 大小 | 下載連結 |
|-----------|------|------|---------|
| 待補充 | Pose Control | ~GB | 待補充 |

### 其他 Models

放置位置：`comfyui_dev/models/`

| Model 名稱 | 用途 | 大小 | 下載連結 |
|-----------|------|------|---------|
| 待補充 | 待補充 | ~GB | 待補充 |

## 🔧 Custom Nodes 清單

以下 custom nodes 已包含在 git 中（`comfyui_dev/custom_nodes/`）：

### 核心 Nodes

| Node 名稱 | Repository | 用途 | Python 依賴 |
|----------|-----------|------|------------|
| ComfyUI-Manager | [ltdrdata/ComfyUI-Manager](https://github.com/ltdrdata/ComfyUI-Manager) | 管理其他 custom nodes | GitPython, toml, rich |
| ComfyUI-AnimateDiff-Evolved | [Kosinkadink/ComfyUI-AnimateDiff-Evolved](https://github.com/Kosinkadink/ComfyUI-AnimateDiff-Evolved) | AnimateDiff 動畫生成 | - |
| ComfyUI-VideoHelperSuite | [Kosinkadink/ComfyUI-VideoHelperSuite](https://github.com/Kosinkadink/ComfyUI-VideoHelperSuite) | 影片處理工具 | imageio, imageio-ffmpeg |

### 專案特定 Nodes

| Node 名稱 | Repository | 用途 | 備註 |
|----------|-----------|------|------|
| ComfyUI-WanVideoWrapper | 待補充 | Wan Video 封裝 | Animate Dance 使用 |
| ComfyUI-Ovi | 待補充 | 專案自訂 nodes | 待補充 |
| SteadyDancer | 待補充 | Human Dance 功能 | 待補充 |

### 輔助 Nodes

| Node 名稱 | Repository | 用途 |
|----------|-----------|------|
| ComfyUI-Impact-Pack | [ltdrdata/ComfyUI-Impact-Pack](https://github.com/ltdrdata/ComfyUI-Impact-Pack) | 影像處理增強 |
| ComfyUI-Inspire-Pack | [ltdrdata/ComfyUI-Inspire-Pack](https://github.com/ltdrdata/ComfyUI-Inspire-Pack) | 工作流程增強 |
| comfyui_controlnet_aux | [Fannovel16/comfyui_controlnet_aux](https://github.com/Fannovel16/comfyui_controlnet_aux) | ControlNet 預處理器 |
| ComfyUI-Advanced-ControlNet | [Kosinkadink/ComfyUI-Advanced-ControlNet](https://github.com/Kosinkadink/ComfyUI-Advanced-ControlNet) | 進階 ControlNet |
| rgthree-comfy | [rgthree/rgthree-comfy](https://github.com/rgthree/rgthree-comfy) | UI 增強 |
| was-node-suite-comfyui | [WASasquatch/was-node-suite-comfyui](https://github.com/WASasquatch/was-node-suite-comfyui) | 通用工具集 |

## 📥 下載指引

### 方法 1: 手動下載

```bash
# 進入 models 目錄
cd comfyui_dev/ComfyUI/models/checkpoints

# 下載 model（範例）
wget <model-url> -O model_name.safetensors

# 或使用 curl
curl -L <model-url> -o model_name.safetensors
```

### 方法 2: 使用下載腳本（建議）

可以創建一個下載腳本 `download_models.sh`：

```bash
#!/bin/bash
# download_models.sh

BASE_DIR="comfyui_dev/ComfyUI/models"

# Checkpoints
mkdir -p $BASE_DIR/checkpoints
cd $BASE_DIR/checkpoints
# wget <checkpoint-url>

# VAE
mkdir -p $BASE_DIR/vae
cd $BASE_DIR/vae
# wget <vae-url>

# LoRA
mkdir -p $BASE_DIR/loras
cd $BASE_DIR/loras
# wget <lora-url>

echo "Models 下載完成！"
```

執行：
```bash
chmod +x download_models.sh
./download_models.sh
```

## 🔄 同步 Models (Dev ↔ Prod)

由於 Prod 環境共享 Dev 的 models，只需在 Dev 環境下載即可：

```bash
# Dev 環境下載 models
cd comfyui_dev/ComfyUI/models
# 下載所有必要的 models

# Prod 會透過 docker volume 共享這些 models（唯讀）
# 參考 comfyui-engine/docker-compose.yml 的 volume 設定
```

## 📊 磁碟空間需求

| 類型 | 預估大小 |
|------|---------|
| Checkpoints | ~50-100 GB |
| VAE | ~1-5 GB |
| LoRA | ~5-10 GB |
| ControlNet | ~5-10 GB |
| 其他 | ~10-20 GB |
| **總計** | **~70-145 GB** |

建議預留至少 **200 GB** 可用空間。

## ⚙️ 安裝 Custom Nodes 的 Python 依賴

大部分依賴已在 Docker image 中安裝，但如果有新增的 custom nodes：

```bash
# 進入 container
docker exec -it comfyui-dev-engine bash

# 安裝 custom node 的依賴
cd /root/custom_nodes/<node-name>
pip install -r requirements.txt

# 重啟 ComfyUI
exit
docker compose restart comfyui-dev-engine
```

## 🔍 驗證 Models 和 Nodes

### 檢查 Models

```bash
# 列出所有 checkpoints
ls -lh comfyui_dev/ComfyUI/models/checkpoints/

# 列出所有 LoRA
ls -lh comfyui_dev/ComfyUI/models/loras/
```

### 檢查 Custom Nodes

```bash
# 查看 ComfyUI 日誌
docker logs comfyui-dev-engine 2>&1 | grep "Import times"

# 應該看到所有 custom nodes 載入成功
```

## 📝 更新此文檔

當新增或移除 models/custom nodes 時，請更新此文檔：

1. 在對應的表格中新增/移除項目
2. 更新磁碟空間需求
3. 提交到 git

---

**注意**: 本文檔中標註「待補充」的項目需要根據實際使用的 models 填寫完整資訊。
