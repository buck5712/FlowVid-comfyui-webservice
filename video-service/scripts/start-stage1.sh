#!/bin/bash
# 阶段1快速原型启动脚本

set -e

echo "🚀 Starting ComfyUI Video Service - Stage 1"
echo "=========================================="

# 获取脚本所在目录
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_ROOT"

# 检查 .env 文件
if [ ! -f ".env" ]; then
    echo "❌ .env file not found!"
    exit 1
fi

# 检查 Python 版本
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 not found!"
    exit 1
fi

echo "✓ Python version: $(python3 --version)"

# 创建虚拟环境（可选）
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# 激活虚拟环境
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# 安装依赖
echo "📥 Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r backend/requirements.txt

# 检查 ComfyUI 是否运行
echo "🔍 Checking ComfyUI connection..."
COMFYUI_URL=$(grep COMFYUI_URL .env | cut -d '=' -f2)
if curl -s -f "$COMFYUI_URL/system_stats" > /dev/null 2>&1; then
    echo "✓ ComfyUI is running at $COMFYUI_URL"
else
    echo "⚠️  Warning: ComfyUI might not be running at $COMFYUI_URL"
    echo "   Please start ComfyUI first!"
fi

# 创建必要的目录
echo "📁 Creating directories..."
mkdir -p /tmp/comfyui-videos
mkdir -p /tmp/comfyui-temp

# 启动服务
echo ""
echo "=========================================="
echo "🎬 Starting FastAPI server..."
echo "=========================================="
echo ""
echo "API will be available at: http://localhost:8096"
echo "Test UI will be available at: http://localhost:8096/"
echo ""
echo "Press Ctrl+C to stop"
echo ""

cd backend/app
python3 main_simple.py

