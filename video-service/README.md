# ComfyUI Video Service

基于 ComfyUI 的视频生成服务，提供友好的 Web 界面和 API。

## 功能特性

- 🎬 多场景视频生成
- 🔄 自动视频拼接
- 📊 实时进度监控
- 🎨 友好的 Web 界面
- 🚀 异步任务处理

## 技术栈

- **后端**: FastAPI, Celery, Redis
- **前端**: Nuxt 3, Vue 3, TypeScript
- **视频处理**: FFmpeg
- **AI 引擎**: ComfyUI

## 快速开始

### 阶段 1：快速原型

```bash
# 1. 启动 ComfyUI（已有）
cd /home/buck.hsu@SUNSYS/comfyui/comfyui-engine
docker compose up -d comfyui-nightly

# 2. 安装 Python 依赖
cd /home/buck.hsu@SUNSYS/comfyui-video-service/backend
pip install -r requirements.txt

# 3. 启动后端
python app/main_simple.py

# 4. 打开测试界面
# 浏览器访问：http://localhost:8096/
```

## 项目结构

```
comfyui-video-service/
├── backend/              # 后端服务
│   ├── app/             # FastAPI 应用
│   └── services/        # 业务服务
├── frontend/            # 前端应用
├── workflow-templates/  # ComfyUI workflow 模板
└── scripts/            # 工具脚本
```

## 开发计划

- [x] 阶段 0：环境准备
- [ ] 阶段 1：快速原型
- [ ] 阶段 2：核心服务
- [ ] 阶段 3：任务队列
- [ ] 阶段 4：前端完善
- [ ] 阶段 5：数据持久化
- [ ] 阶段 6：Docker 整合

## License

MIT

