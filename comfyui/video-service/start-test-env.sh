#!/bin/bash
# Video Service 測試環境啟動腳本

set -e

echo "🎥 Video Service 測試環境啟動"
echo "========================================"

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# 檢查 ComfyUI 測試環境
echo "📋 步驟 1: 檢查 ComfyUI 測試環境"
echo "----------------------------------------"

if docker ps | grep comfyui-test > /dev/null; then
    echo -e "${GREEN}✅ ComfyUI 測試環境正在運行${NC}"
else
    echo -e "${RED}❌ ComfyUI 測試環境未運行${NC}"
    echo "請先執行："
    echo "  cd ../comfyui-engine && ./setup-test-env.sh"
    exit 1
fi

# 檢查連接
if curl -s http://localhost:8190/system_stats > /dev/null 2>&1; then
    echo -e "${GREEN}✅ ComfyUI 測試環境連接正常${NC}"
else
    echo -e "${YELLOW}⚠️  無法連接 ComfyUI 測試環境${NC}"
fi

echo ""
echo "📋 步驟 2: 啟動 Video Service 測試環境"
echo "----------------------------------------"

echo "🚀 啟動 video-service-test..."
docker compose -f docker-compose.test.yml up -d

echo "⏳ 等待服務啟動（約 10 秒）..."
sleep 10

# 檢查服務
if curl -s http://localhost:8098/health > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Video Service 測試環境啟動成功！${NC}"
else
    echo -e "${YELLOW}⚠️  Video Service 可能還在啟動中${NC}"
fi

echo ""
echo "========================================"
echo -e "${GREEN}✅ 測試環境啟動完成！${NC}"
echo ""
echo "📊 服務資訊："
echo "  ComfyUI 測試: http://192.168.7.212:8190"
echo "  Video API 測試: http://192.168.7.212:8098"
echo "  測試資料庫: localhost:5434"
echo ""
echo "🔍 查看日誌："
echo "  docker logs -f video-service-test"
echo "  docker logs -f test-postgres"
echo ""
echo "🧪 測試 API："
echo "  curl http://localhost:8098/health"
echo "  curl http://localhost:8098/api/history"
echo ""
echo "🛑 停止測試環境："
echo "  docker compose -f docker-compose.test.yml down"
echo ""






