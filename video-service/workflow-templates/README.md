# Workflow Templates

这个目录用于存储 ComfyUI workflow 模板。

## 如何创建模板

1. 在 ComfyUI Web 界面中设计你的 workflow
2. 点击 "Save (API Format)" 保存 workflow 为 JSON
3. 将 JSON 文件放在这个目录
4. 在 API 调用时通过 `workflow_template` 参数指定模板名称

## 模板格式

模板文件应该是标准的 ComfyUI workflow JSON 格式。

### 示例

```json
{
  "6": {
    "inputs": {
      "text": "your prompt here",
      ...
    },
    "class_type": "CLIPTextEncode"
  },
  ...
}
```

## 参数替换

在 `main_simple.py` 中的 `generate_video` 函数里，你可以通过修改 `params` 字典来替换 workflow 中的特定参数：

```python
params = {
    "6": {"text": request.prompt},  # 节点 6 的 text 参数
    "5": {
        "width": request.width,
        "height": request.height,
        "num_frames": request.num_frames
    }
}
```

## 注意事项

- 节点 ID（如 "6", "5"）需要与你的实际 workflow 匹配
- 参数名称（如 "text", "width"）需要与节点的输入参数匹配
- 建议先在 ComfyUI 界面测试 workflow，确保能正常运行
- 导出时选择 "API Format"，而不是普通的保存格式




