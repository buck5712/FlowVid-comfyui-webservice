# 🎬 WanAnimate Workflow 完整执行流程

## 📊 总览

这个 workflow 包含 **56 个节点**，分为 **7 个主要阶段**，从输入加载到最终视频输出。

---

## 🔄 完整执行流程（按时间顺序）

```
输入图像/视频
    ↓
[Stage 1] 加载所有输入资源
    ↓
[Stage 2] 加载 AI 模型
    ↓
[Stage 3] 处理文本提示词
    ↓
[Stage 4] 预处理图像和视频帧
    ↓
[Stage 5] AI 生成视频
    ↓
[Stage 6] 后处理（分割、遮罩）
    ↓
[Stage 7] 保存输出视频
    ↓
输出多个视频文件
```

---

## 📝 详细阶段说明

### **Stage 1: 输入加载** 🎯

**作用**: 加载用户提供的所有输入资源

| 节点ID | 名称 | 功能 | 输入 |
|--------|------|------|------|
| **123** | Load Image | 加载主图像 | `image_path` (您上传的主图像) |
| **75** | Load Image | 加载参考图像 | `reference_image` (您上传的参考图) |
| **61** | Load Video | 加载输入视频 | `load_video` (您上传的视频) |
| **22** | VAE Loader | 加载 VAE 模型 | `wan_2.1_vae.safetensors` |
| **38** | Model Loader | 加载主模型 | `Wan2_2-Animate-14B` (14B 参数的大模型) |

**输出**: 原始图像、视频帧、VAE、主模型

---

### **Stage 2: 模型加载** 🤖

**作用**: 加载各种 AI 辅助模型

| 节点ID | 名称 | 功能 | 模型 |
|--------|------|------|------|
| **114** | SeC Model Loader | 加载视频分割模型 | `SeC-4B-fp16.safetensors` (4B 参数) |
| **117** | Florence2 Loader | 加载图像理解模型 | Florence2 (微软的视觉语言模型) |
| **83** | CLIP Vision | 加载视觉编码器 | CLIP Vision Model |

**输出**: 各种辅助 AI 模型

**说明**:
- **SeC**: 用于人物/背景分割
- **Florence2**: 用于理解图像内容并生成描述
- **CLIP Vision**: 用于理解图像语义

---

### **Stage 3: 文本编码** ✍️

**作用**: 处理和编码文本提示词，引导 AI 生成

#### **执行顺序**:

```
1. [135] CR Prompt Text
   输入: "A girl from anime style, she has a pair of red eyes..."
   输出: 角色描述文本

2. [119] CR Prompt Text
   输入: "she is dancing"
   输出: 动作描述文本

3. [116] Florence2 Run
   输入: 主图像
   输出: AI 自动生成的图像描述

4. [118] Join String Multi
   作用: 合并三个文本
   输出: "A girl from anime style, [图像描述], she is dancing"

5. [29] WanVideo TextEncode
   作用: 将文本编码为 AI 可以理解的向量
   输入: 合并后的 prompt + negative_prompt
   输出: 文本嵌入向量 (text embeddings)
```

**最终输出**: 
- Positive embeddings (正面引导)
- Negative embeddings (负面排除)

---

### **Stage 4: 图像预处理** 🖼️

**作用**: 准备图像输入，提取特征

#### **4.1 图像调整**

| 节点 | 功能 |
|------|------|
| **98** | 调整参考图像大小 (resize to target resolution) |
| **122** | 调整主图像大小 |

#### **4.2 姿态检测**

```
[127] DWPose Estimator
  输入: 主图像
  功能: 检测人物姿态（骨骼关键点）
  输出: 姿态关键点数据
```

#### **4.3 人脸遮罩**

```
[130] Face Mask From Pose
  输入: 姿态关键点
  功能: 根据姿态生成脸部遮罩
  输出: 脸部区域遮罩
```

#### **4.4 视频分割**

```
[113] SeC Video Segmentation
  输入: 输入视频 + 注释帧
  功能: 分割出人物和背景
  输出: 人物遮罩序列
  
[57] GrowMask
  功能: 扩大遮罩边缘
  
[59] Blockify Mask
  功能: 块状化遮罩（降低精度，提高泛化）
```

#### **4.5 图像裁剪与合成**

```
[129] Image Crop By Mask
  输入: 视频 + 脸部遮罩
  功能: 根据遮罩裁剪人物
  输出: 裁剪后的人物图像序列

[14] Image Concatenate Multi
  功能: 将多个图像拼接成参考图
  输入: 
    - 调整大小的参考图
    - 裁剪的人物
    - 姿态图
    - 分割mask
  输出: 4合1 的参考图

[2] Image Concatenate Multi
  功能: 最终拼接
  输出: 完整的条件图像
```

**最终输出**: 处理好的条件图像，用于引导 AI 生成

---

### **Stage 5: AI 视频生成** 🎨

**作用**: 核心 AI 生成阶段

#### **5.1 图像编码**

```
[97] WanVideo ClipVision Encode
  输入: CLIP Vision 模型 + 调整后的图像
  功能: 将图像编码为视觉特征向量
  输出: 图像嵌入 (image embeddings)
```

#### **5.2 特征融合**

```
[92] WanVideo Animate Embeds
  输入: 
    - 图像嵌入
    - 其他条件
  功能: 将图像特征转换为动画特征
  输出: 动画嵌入 (animate embeddings)
```

#### **5.3 加载 LoRA**

```
[37] WanVideo LoraSelect Multi
  功能: 选择多个 LoRA 微调模型
  LoRA列表:
    1. WanAnimate_relight_lora (光照)
    2. i2v_lightx2v_4steps_lora (图生视频)
    3. lightx2v_T2V_14B_cfg_step (步数蒸馏)
    4. Wan2.2-Fun-A14B-InP (低噪音)

[18] WanVideo Set LoRAs
  功能: 应用选中的 LoRA 到模型
```

#### **5.4 设置生成参数**

```
[23] WanVideo Context Options
  参数:
    - context_frames: 77 (上下文帧数)
    - context_stride: 4 (步长)
    - context_overlap: 32 (重叠帧数)
    - context_schedule: static_standard
  
[21] Torch Compile Settings
  功能: 优化模型编译设置
  
[20] WanVideo Encode
  功能: 编码设置
```

#### **5.5 生成潜在表示 (核心)**

```
[86] WanVideo Sampler ⭐⭐⭐ 最核心的节点
  输入:
    - 模型 (14B 参数)
    - 文本嵌入 (正面 + 负面)
    - 图像嵌入
    - 动画嵌入
    - 上下文选项
  
  参数:
    - steps: 4 (生成步数)
    - cfg: 1.0 (引导强度)
    - seed: 随机种子
    - sampler: 采样器类型
    - scheduler: 调度器
  
  执行过程:
    1. 从随机噪声开始
    2. 根据文本和图像引导，逐步去噪
    3. 通过多次迭代，生成视频的潜在表示
    4. 使用 LoRA 和条件控制风格和内容
  
  输出: 潜在视频 (latent video samples)
  
  ⏱️ 这一步最耗时，占总时间的 80-90%
```

#### **5.6 解码为像素**

```
[31] WanVideo Decode
  输入: 
    - VAE 模型
    - 潜在视频样本
  
  功能: 将潜在表示解码为实际像素
  
  参数:
    - enable_vae_tiling: 分块解码（节省显存）
    - tile_size: 272x272
  
  输出: 生成的视频帧序列 (图像)
```

---

### **Stage 6: 后处理** 🎭

**作用**: 对生成的视频进行二次处理

#### **6.1 可视化遮罩**

```
[65] Draw Mask On Image
  输入: 原始视频 + 分割遮罩
  功能: 在视频上绘制分割结果
  输出: 带遮罩可视化的视频

[82] Draw Mask On Image
  功能: 绘制块状遮罩可视化
```

#### **6.2 服装分割**

```
[102] Clothing Segmentation
  输入: 视频帧
  功能: 分割衣服区域
  输出: 衣服遮罩
  
[103] Preview Image
  功能: 预览分割结果
```

#### **6.3 帧批处理**

```
[42] ImageFromBatch
  功能: 从批次中提取特定帧

[134] Image From Batch
  功能: 批量处理帧

[124] RepeatImageBatch
  功能: 重复图像帧
```

---

### **Stage 7: 输出保存** 💾

**作用**: 将处理好的视频保存为文件

#### **输出多个版本的视频**:

```
[35] Video Combine
  输入: 裁剪后的人物视频
  输出: WanVideo2_1_T2V_xxxxx.mp4
  用途: 裁剪版本

[53] Video Combine
  输入: 带分割遮罩的视频
  输出: Sec/masked_xxxxx.mp4
  用途: 分割可视化版本

[67] Video Combine ⭐ 主要输出
  输入: 生成的完整视频 + 原始音频
  输出: Wanimate_xxxxx.mp4
  用途: 最终生成的视频（这是您想要的）

[69] Video Combine
  输入: 块状遮罩可视化
  输出: WanVideo2_1_T2V_xxxxx.mp4
  用途: 调试用
```

**参数**:
- frame_rate: 24 fps (您设置的)
- format: h264-mp4
- crf: 20 (质量)
- save_output: true

---

## ⏱️ 时间分配估计

假设总共需要 5 分钟完成：

| 阶段 | 操作 | 预计时间 | 占比 |
|------|------|----------|------|
| Stage 1 | 加载输入 | 5秒 | 2% |
| Stage 2 | 加载模型 | 10秒 | 3% |
| Stage 3 | 文本编码 | 5秒 | 2% |
| Stage 4 | 图像预处理 | 20秒 | 7% |
| **Stage 5** | **AI 生成** | **240秒** | **80%** ⭐ |
| Stage 6 | 后处理 | 10秒 | 3% |
| Stage 7 | 保存视频 | 10秒 | 3% |

**最耗时的是 Stage 5 的 [86] WanVideo Sampler 节点！**

---

## 🎯 关键节点详解

### **节点 86: WanVideo Sampler** ⭐⭐⭐

这是整个 workflow 的核心，执行实际的 AI 生成：

```python
# 简化的伪代码
def wanvideo_sampler(
    model,           # 14B 参数的大模型
    text_embeds,     # 文本引导
    image_embeds,    # 图像引导
    steps=4,         # 迭代步数
    cfg=1.0,         # 引导强度
):
    # 1. 初始化随机噪声
    latent = random_noise(shape=(frames, height, width))
    
    # 2. 迭代去噪
    for step in range(steps):
        # 预测噪声
        noise_pred = model(
            latent, 
            text_embeds, 
            image_embeds,
            timestep=step
        )
        
        # 去除预测的噪声
        latent = latent - noise_pred * alpha
        
        # 应用上下文窗口（处理长视频）
        latent = apply_context_window(
            latent,
            context_frames=77,
            overlap=32,
            stride=4
        )
    
    # 3. 返回生成的潜在表示
    return latent
```

**为什么这么慢？**
- 14B 参数模型（140 亿个参数）
- 需要处理多帧视频
- 每一步都需要完整的模型推理
- 使用上下文窗口机制（分块处理）

---

## 🔄 数据流向图

```
用户输入 (3个文件)
    ↓
┌──────────────────────────────────────┐
│ Stage 1: 加载资源                     │
│  • 主图像 (123)                       │
│  • 参考图像 (75)                      │
│  • 输入视频 (61)                      │
│  • VAE + Model (22, 38)              │
└──────────────────────────────────────┘
    ↓
┌──────────────────────────────────────┐
│ Stage 3: 文本处理                     │
│  角色描述 → ┐                         │
│  动作描述 → ├→ 合并 → 编码 (29)      │
│  AI 描述 → ┘                          │
└──────────────────────────────────────┘
    ↓
┌──────────────────────────────────────┐
│ Stage 4: 图像处理                     │
│  • 调整大小 (98, 122)                │
│  • 姿态检测 (127)                    │
│  • 人物分割 (113)                    │
│  • 图像合成 (14, 2)                  │
└──────────────────────────────────────┘
    ↓
┌──────────────────────────────────────┐
│ Stage 5: AI 生成 ⭐                   │
│  图像编码 (97)                        │
│      ↓                                │
│  应用 LoRA (18, 37)                  │
│      ↓                                │
│  【核心生成】(86) ← 80% 时间          │
│      ↓                                │
│  VAE 解码 (31)                        │
└──────────────────────────────────────┘
    ↓
┌──────────────────────────────────────┐
│ Stage 7: 保存输出                     │
│  • Wanimate_xxxxx.mp4 (主输出) ⭐    │
│  • Sec/masked_xxxxx.mp4 (分割版)     │
│  • 其他调试版本                       │
└──────────────────────────────────────┘
    ↓
最终视频文件
```

---

## 💡 优化建议

### 如果想加快速度：

1. **减少 steps** (节点86)
   - 当前: 4 步
   - 可以: 2-3 步（质量略降）

2. **减少 context_frames** (节点23)
   - 当前: 77 帧
   - 可以: 32-48 帧（显存占用减少）

3. **关闭某些后处理**
   - 禁用服装分割 (102)
   - 禁用某些可视化输出

4. **使用 FP8 量化**
   - 当前: FP16
   - 改为: FP8 (速度快 2 倍，质量略降)

---

## 📊 资源消耗

| 资源 | 消耗 | 说明 |
|------|------|------|
| **GPU 显存** | ~19GB | 14B 模型 + 77帧上下文 |
| **系统内存** | ~8GB | 图像/视频缓存 |
| **磁盘空间** | ~50GB | 模型文件 |
| **输出大小** | ~50-200MB | 取决于视频长度和质量 |

---

## 🎬 输出文件

您会得到多个视频文件：

1. **Wanimate_00001.mp4** ⭐ 主要输出
   - 完整的生成视频
   - 包含原始音频
   - 这是您想要的最终结果

2. **Sec/masked_00001.mp4**
   - 显示人物分割遮罩
   - 用于调试

3. **WanVideo2_1_T2V_00001.mp4**
   - 其他中间结果

---

**总结**: 这是一个非常复杂的 AI 视频生成 pipeline，涉及多个深度学习模型的协同工作，从文本和图像输入，通过 14B 参数的大模型生成视频，最后输出多个版本的结果。核心瓶颈在 Stage 5 的采样阶段。

有任何具体阶段想要深入了解吗？🚀




