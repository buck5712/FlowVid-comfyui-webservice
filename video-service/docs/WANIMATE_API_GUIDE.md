# WanAnimate API 使用指南

## 📋 API 参数说明

### Level 1: 必须参数

| 参数 | 类型 | 说明 | 示例 |
|------|------|------|------|
| `image_path` | string | 主输入图像文件名（相对于 ComfyUI input 目录） | `"my_image.png"` |
| `reference_image` | string | 参考图像文件名（相对于 ComfyUI input 目录） | `"reference.png"` |
| `load_video` | string | 输入视频文件名（相对于 ComfyUI input 目录） | `"input_video.mp4"` |
| `prompt` | string | 视频生成提示词（**有默认值**） | `"A girl is dancing"` |

### Level 2: 常用可选参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `negative_prompt` | string | （长文本）| 负面提示词，要避免的内容 |
| `frame_rate` | int | 24 | 输出视频帧率（1-60） |

### 其他参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `workflow_template` | string | `"wan-animate"` | 使用的 workflow 模板 |

---

## 🚀 使用示例

### 示例 1：最简单的调用

```bash
curl -X POST http://localhost:8096/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "image_path": "Gemini_Generated_Image_owxxt4owxxt4owxx.png",
    "reference_image": "Gemini_Generated_Image_ejkupnejkupnejku.png",
    "load_video": "TikSave.io_7550226073661738246.mp4"
  }'
```

**说明**: 
- 使用默认 prompt（"A girl is dancing"）
- 使用默认 negative_prompt
- 使用默认帧率（24 fps）

**响应**:
```json
{
  "task_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "status": "pending",
  "message": "Task submitted successfully"
}
```

---

### 示例 2：自定义提示词

```bash
curl -X POST http://localhost:8096/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "A beautiful girl with long hair is singing on stage",
    "image_path": "singer.png",
    "reference_image": "stage_ref.png",
    "load_video": "performance.mp4"
  }'
```

---

### 示例 3：完整参数

```bash
curl -X POST http://localhost:8096/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "A girl is dancing gracefully",
    "negative_prompt": "blurry, low quality, distorted",
    "image_path": "dancer.png",
    "reference_image": "dance_style.png",
    "load_video": "dance_motion.mp4",
    "frame_rate": 30
  }'
```

---

## 📊 查询任务状态

### 获取任务状态

```bash
curl http://localhost:8096/api/status/{task_id}
```

**响应示例**:
```json
{
  "task_id": "xxx",
  "status": "running",
  "progress": 50.0,
  "message": null,
  "result": null
}
```

**状态值**:
- `pending`: 等待处理
- `running`: 正在生成
- `completed`: 完成
- `error`: 错误

---

### 获取生成结果

```bash
curl http://localhost:8096/api/result/{task_id}
```

**响应示例**:
```json
{
  "task_id": "xxx",
  "status": "completed",
  "videos": [
    {
      "filename": "WanVideo2_1_T2V_00001.mp4",
      "url": "http://localhost:8189/view?filename=WanVideo2_1_T2V_00001.mp4&type=output",
      "subfolder": "",
      "type": "output",
      "format": "video"
    }
  ],
  "outputs": {...}
}
```

---

## 🎨 使用测试界面

1. 确保服务正在运行（端口 8096）
2. 打开浏览器访问：`http://localhost:8096/`
3. 填写表单：
   - **主图像**: 输入已上传到 ComfyUI 的图像文件名
   - **参考图像**: 输入参考图像文件名
   - **输入视频**: 输入视频文件名
   - **提示词**: 可选，留空使用默认值
   - **负面提示词**: 可选，留空使用默认值
   - **帧率**: 可选，默认 24
4. 点击"开始生成"
5. 实时查看进度
6. 生成完成后自动播放视频

---

## 📁 文件准备

### 上传文件到 ComfyUI

文件需要先上传到 ComfyUI 的 input 目录：

```bash
# 容器内路径（如果使用 Docker）
/root/ComfyUI/input/

# 主机路径（根据您的挂载配置）
/home/buck.hsu@SUNSYS/comfyui/comfyui-engine/ComfyUI/input/
```

### 示例：上传文件

```bash
# 复制图像到 input 目录
cp my_image.png /home/buck.hsu@SUNSYS/comfyui/comfyui-engine/ComfyUI/input/

# 复制视频到 input 目录
cp my_video.mp4 /home/buck.hsu@SUNSYS/comfyui/comfyui-engine/ComfyUI/input/
```

### 查看已有文件

```bash
ls /home/buck.hsu@SUNSYS/comfyui/comfyui-engine/ComfyUI/input/
```

---

## 🔧 默认值配置

默认提示词存储在：
```
workflow-templates/default_prompts.json
```

内容：
```json
{
  "character_prompt": "A girl from anime style, she has a pair of red eyes,...",
  "action_prompt": "she is dancing",
  "negative_prompt": "色调艳丽，过曝，静态，..."
}
```

您可以编辑这个文件来修改默认值。

---

## ⚠️ 常见问题

### 1. 文件找不到错误

**错误**: ComfyUI 提示图像或视频文件不存在

**解决**: 
- 确保文件已上传到 ComfyUI 的 input 目录
- 检查文件名是否正确（区分大小写）
- 使用相对路径，不要包含目录

### 2. 提交任务失败

**错误**: "Failed to submit workflow"

**解决**:
- 检查 ComfyUI 是否运行：`curl http://localhost:8189/system_stats`
- 查看 ComfyUI 日志：`docker logs comfyui-nightly`
- 确保所有必需的模型和节点已安装

### 3. 任务一直 pending

**原因**: workflow 可能有错误

**解决**:
- 在 ComfyUI 界面手动运行一次 workflow
- 检查 ComfyUI 日志中的错误信息

---

## 📝 Python 调用示例

```python
import requests
import time

# 1. 提交任务
response = requests.post(
    'http://localhost:8096/api/generate',
    json={
        'image_path': 'my_image.png',
        'reference_image': 'reference.png',
        'load_video': 'video.mp4',
        'prompt': 'A girl is dancing',
    }
)

task_id = response.json()['task_id']
print(f"任务ID: {task_id}")

# 2. 轮询状态
while True:
    status_response = requests.get(f'http://localhost:8096/api/status/{task_id}')
    status_data = status_response.json()
    
    print(f"状态: {status_data['status']} - 进度: {status_data['progress']}%")
    
    if status_data['status'] in ['completed', 'error']:
        break
    
    time.sleep(2)

# 3. 获取结果
if status_data['status'] == 'completed':
    result_response = requests.get(f'http://localhost:8096/api/result/{task_id}')
    result_data = result_response.json()
    
    print("生成的视频:")
    for video in result_data['videos']:
        print(f"  - {video['filename']}")
        print(f"    URL: {video['url']}")
```

---

## 🎯 下一步

- [ ] 添加文件上传功能（让用户可以直接上传文件）
- [ ] 添加进度 WebSocket 推送（实时进度）
- [ ] 添加任务队列管理（Celery）
- [ ] 添加用户认证
- [ ] 添加数据库持久化

---

**祝您使用愉快！** 🎉




