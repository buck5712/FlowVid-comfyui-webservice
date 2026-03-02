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

## 🎯 必要的 Models（依 Workflow 對照）

以下清單由 `comfyui-video-service/workflow-templates/` 內實際使用的節點彙整而來。

---

### Workflow: `wan-animate.json`（Animate Dance）

| 類型 | 檔案名稱 | 建議放置目錄 | 對應節點 |
|------|----------|--------------|----------|
| **WanVideo 主模型** | `WanAnimate/Wan2_2-Animate-14B_fp8_e4m3fn_scaled_KJ.safetensors` | `loras/` 或專案 Wan 模型目錄 | WanVideoModelLoader |
| **VAE** | `wan_2.1_vae.safetensors` | `vae/` | WanVideoVAELoader |
| **LoRA** | `WanAnimate/WanAnimate_relight_lora_fp16.safetensors` | `loras/WanAnimate/` | WanVideoLoraSelectMulti |
| **LoRA** | `WanAnimate/wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors` | `loras/WanAnimate/` | WanVideoLoraSelectMulti |
| **LoRA** | `WanAnimate/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank256_bf16.safetensors` | `loras/WanAnimate/` | WanVideoLoraSelectMulti |
| **LoRA** | `WanAnimate/Wan2.2-Fun-A14B-InP-low-noise-HPS2.1.safetensors` | `loras/WanAnimate/` | WanVideoLoraSelectMulti |
| **Text Encoder** | `umt5-xxl-enc-bf16.safetensors` | 依 WanVideo 節點說明（多為專用目錄） | WanVideoTextEncodeCached |
| **CLIP Vision** | `clip_vision_h.safetensors` | `clip_vision/` | CLIPVisionLoader |
| **Segmentation** | `SeC-4B-fp16.safetensors` | SeC custom node 指定目錄 | SeCModelLoader |
| **Caption** | `Florence-2-base-PromptGen-v1.5` | Florence2 節點 / Hugging Face 快取 | Florence2ModelLoader |
| **Pose / Detection** | `yolox_l.torchscript.pt` | ControlNet aux / DWPose 節點目錄 | DWPreprocessor (bbox_detector) |
| **Pose / Detection** | `dw-ll_ucoco_384_bs5.torchscript.pt` | ControlNet aux / DWPose 節點目錄 | DWPreprocessor (pose_estimator) |

---

### Workflow: `SteadyDancer.json`（Human Dance / SteadyDancer）

| 類型 | 檔案名稱 | 建議放置目錄 | 對應節點 |
|------|----------|--------------|----------|
| **WanVideo 主模型** | `WanVideo/Wan21_SteadyDancer_fp8_e4m3fn_scaled_KJ.safetensors` | `loras/` 或專案 Wan 模型目錄 | WanVideoModelLoader |
| **VAE** | `wan_2.1_vae.safetensors` | `vae/` | WanVideoVAELoader |
| **LoRA** | `Wan/lightx2v_I2V_14B_480p_cfg_step_distill_rank256_bf16.safetensors` | `loras/Wan/` | WanVideoLoraSelect |
| **Text Encoder** | `umt5-xxl-enc-bf16.safetensors` | 依 WanVideo 節點說明 | WanVideoTextEncodeCached |
| **CLIP Vision** | `clip_vision_h.safetensors` | `clip_vision/` | CLIPVisionLoader |
| **ONNX Pose** | `vitpose_h_wholebody_model.onnx` | ONNX Detection 節點目錄 | OnnxDetectionModelLoader |
| **ONNX YOLO** | `yolo_model/yolov10m.onnx` | ONNX Detection 節點目錄（子目錄 `yolo_model/`） | OnnxDetectionModelLoader |
| **VAE (Qwen)** | `qwen_image_vae.safetensors` | `vae/` | VAELoader |
| **CLIP (Qwen)** | `qwen_2.5_vl_7b_fp8_scaled.safetensors` | `clip/` | CLIPLoader |
| **ControlNet** | `Qwen-Image-InstantX-ControlNet-Union.safetensors` | `controlnet/` | ControlNetLoader |
| **UNet** | `Qwen-Image-Edit-2509_fp8_e4m3fn.safetensors` | `unet/` | UNETLoader |
| **LoRA (Qwen)** | `qwen/Qwen-Image-Edit-2509-Lightning-4steps-V1.0-fp32.safetensors` | `loras/qwen/` | LoraLoaderModelOnly |

---

### 依類型彙總（方便按目錄下載）

#### Checkpoints / Wan 主模型（依 custom node 或 `models/` 約定）

| Model 名稱 | 使用 Workflow | 說明 |
|-----------|----------------|------|
| `WanVideo/Wan21_SteadyDancer_fp8_e4m3fn_scaled_KJ.safetensors` | SteadyDancer | Human Dance 主模型 |
| `WanAnimate/Wan2_2-Animate-14B_fp8_e4m3fn_scaled_KJ.safetensors` | wan-animate | Animate Dance 主模型 |

#### VAE（放置於 `comfyui_dev/ComfyUI/models/vae/`）

| Model 名稱 | 使用 Workflow |
|-----------|----------------|
| `wan_2.1_vae.safetensors` | wan-animate, SteadyDancer |
| `qwen_image_vae.safetensors` | SteadyDancer（Qwen 圖像編輯） |

#### LoRA（放置於 `comfyui_dev/ComfyUI/models/loras/`，子目錄如 `Wan/`、`WanAnimate/`、`qwen/`）

| Model 名稱 | 使用 Workflow |
|-----------|----------------|
| `Wan/lightx2v_I2V_14B_480p_cfg_step_distill_rank256_bf16.safetensors` | SteadyDancer |
| `WanAnimate/WanAnimate_relight_lora_fp16.safetensors` | wan-animate |
| `WanAnimate/wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors` | wan-animate |
| `WanAnimate/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank256_bf16.safetensors` | wan-animate |
| `WanAnimate/Wan2.2-Fun-A14B-InP-low-noise-HPS2.1.safetensors` | wan-animate |
| `qwen/Qwen-Image-Edit-2509-Lightning-4steps-V1.0-fp32.safetensors` | SteadyDancer |

#### CLIP / CLIP Vision（放置於 `clip/`、`clip_vision/`）

| Model 名稱 | 使用 Workflow |
|-----------|----------------|
| `clip_vision_h.safetensors` | wan-animate, SteadyDancer |
| `qwen_2.5_vl_7b_fp8_scaled.safetensors` | SteadyDancer |

#### ControlNet / UNet（放置於 `controlnet/`、`unet/`）

| Model 名稱 | 使用 Workflow |
|-----------|----------------|
| `Qwen-Image-InstantX-ControlNet-Union.safetensors` | SteadyDancer |
| `Qwen-Image-Edit-2509_fp8_e4m3fn.safetensors` | SteadyDancer（UNet） |

#### Text Encoder（依 WanVideo / custom node 文件）

| Model 名稱 | 使用 Workflow |
|-----------|----------------|
| `umt5-xxl-enc-bf16.safetensors` | wan-animate, SteadyDancer |

#### 其他（Custom Nodes 指定路徑）

| Model 名稱 | 使用 Workflow | 備註 |
|-----------|----------------|------|
| `vitpose_h_wholebody_model.onnx` | SteadyDancer | ViTPose，ONNX 節點目錄 |
| `yolo_model/yolov10m.onnx` | SteadyDancer | YOLO，ONNX 節點目錄 |
| `SeC-4B-fp16.safetensors` | wan-animate | SeC 影片分割 |
| `Florence-2-base-PromptGen-v1.5` | wan-animate | Florence2 標題生成 |
| `yolox_l.torchscript.pt` | wan-animate | DWPose bbox |
| `dw-ll_ucoco_384_bs5.torchscript.pt` | wan-animate | DWPose pose |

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

當新增或變更 workflow 時，請同步更新此文檔：

1. 開啟 `comfyui-video-service/workflow-templates/*.json`，搜尋 `model`、`model_name`、`clip_name`、`vae`、`lora`、`control_net_name`、`unet_name` 等欄位，列出實際用到的檔案。
2. 在「Workflow: xxx」表格中新增或修正該 workflow 的模型清單。
3. 在「依類型彙總」中補上新型號或新路徑。
4. 若有新目錄或 custom node 專用路徑，在「建議放置目錄」或備註中說明。
5. 更新磁碟空間需求（若有必要）。
6. 提交到 git。
