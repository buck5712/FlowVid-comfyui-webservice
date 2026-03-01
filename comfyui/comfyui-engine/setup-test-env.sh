#!/bin/bash
# 測試環境設置腳本

set -e

echo "🧪 ComfyUI 測試環境設置"
echo "========================================"

# 顏色定義
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# 檢查是否在正確的目錄
if [ ! -f "docker-compose.test.yml" ]; then
    echo -e "${RED}❌ 錯誤：請在 comfyui-engine 目錄下執行此腳本${NC}"
    exit 1
fi

echo ""
echo "📋 步驟 1: 建立測試資料目錄"
echo "----------------------------------------"

TEST_DATA_DIR="/home/buck.hsu@SUNSYS/comfyui_data_test"
PROD_DATA_DIR="/home/buck.hsu@SUNSYS/comfyui_data"

if [ -d "$TEST_DATA_DIR" ]; then
    echo -e "${YELLOW}⚠️  測試目錄已存在：$TEST_DATA_DIR${NC}"
    read -p "是否要刪除並重建？(y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "🗑️  刪除舊的測試目錄..."
        rm -rf "$TEST_DATA_DIR"
    else
        echo "跳過目錄建立"
    fi
fi

if [ ! -d "$TEST_DATA_DIR" ]; then
    echo "📁 建立測試目錄結構..."
    mkdir -p "$TEST_DATA_DIR"/{ComfyUI,custom_nodes}
    mkdir -p "$TEST_DATA_DIR"/ComfyUI/{input,output}
    
    echo "🔗 建立符號連結（共享資源）..."
    ln -s "$PROD_DATA_DIR/models" "$TEST_DATA_DIR/models"
    ln -s "$PROD_DATA_DIR/custom_nodes" "$TEST_DATA_DIR/custom_nodes"
    
    echo "📋 複製 ComfyUI 核心程式..."
    cp -r "$PROD_DATA_DIR/ComfyUI" "$TEST_DATA_DIR/" 2>/dev/null || echo "ComfyUI 目錄已存在"
    
    echo -e "${GREEN}✅ 測試目錄建立完成${NC}"
else
    echo -e "${GREEN}✅ 使用現有測試目錄${NC}"
fi

echo ""
echo "📋 步驟 2: 檢查 Docker 網路"
echo "----------------------------------------"

if docker network inspect comfyui_data_comfyui_network >/dev/null 2>&1; then
    echo -e "${GREEN}✅ Docker 網路已存在${NC}"
else
    echo -e "${RED}❌ Docker 網路不存在，請先啟動生產環境${NC}"
    exit 1
fi

echo ""
echo "📋 步驟 3: 啟動測試 ComfyUI"
echo "----------------------------------------"

echo "🚀 啟動 comfyui-test 容器..."
docker compose -f docker-compose.test.yml up -d comfyui-test

echo "⏳ 等待 ComfyUI 啟動（約 30 秒）..."
sleep 30

# 檢查 ComfyUI 是否啟動成功
if curl -s http://localhost:8190/system_stats > /dev/null 2>&1; then
    echo -e "${GREEN}✅ ComfyUI 測試環境啟動成功！${NC}"
    echo "   URL: http://localhost:8190"
else
    echo -e "${YELLOW}⚠️  ComfyUI 可能還在啟動中，請稍後檢查${NC}"
fi

echo ""
echo "========================================"
echo -e "${GREEN}✅ 測試環境設置完成！${NC}"
echo ""
echo "📊 環境資訊："
echo "  ComfyUI 測試: http://localhost:8190"
echo "  資料目錄: $TEST_DATA_DIR"
echo "  網路: comfyui_data_comfyui_network"
echo ""
echo "🔍 檢查容器狀態："
echo "  docker logs -f comfyui-test"
echo ""
echo "🛑 停止測試環境："
echo "  docker compose -f docker-compose.test.yml down"
echo ""

