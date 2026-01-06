#!/bin/bash

# 樱花动漫项目 - 快速开始脚本
# 用法: bash quick-start.sh

set -e

echo "🚀 樱花动漫项目快速开始"
echo "=================================="
echo ""

# 1. FastAPI 后端
echo "📦 1. 安装 FastAPI 依赖..."
cd fastapi_app
pip install -r requirements.txt -q
echo "✅ FastAPI 依赖安装完成"
echo ""

# 2. 前端
echo "📦 2. 安装前端依赖..."
cd ../sakura-comic-vue
npm install -q
echo "✅ 前端依赖安装完成"
echo ""

# 3. 配置提示
echo "⚙️ 3. 配置文件检查..."
if [ ! -f "../fastapi_app/.env" ]; then
    echo "⚠️ 未找到 fastapi_app/.env 文件"
    echo "📝 请创建 .env 文件并配置以下环境变量:"
    echo ""
    echo "# 数据库"
    echo "DATABASE_URL=mysql+pymysql://user:password@localhost/sakura_comic"
    echo ""
    echo "# LLM 配置"
    echo "LLM_PROVIDER=ollama"
    echo "LLM_BASE_URL=http://localhost:11434"
    echo "LLM_MODEL=mistral"
    echo ""
    echo "# 直播配置"
    echo "RTMP_SERVER_URL=rtmp://localhost/live"
    echo "HLS_OUTPUT_PATH=/tmp/hls"
    echo ""
else
    echo "✅ .env 文件已存在"
fi
echo ""

if [ ! -f ".env.local" ]; then
    echo "⚠️ 未找到 sakura-comic-vue/.env.local 文件"
    echo "📝 请创建 .env.local 文件:"
    echo ""
    echo "VITE_API_BASE=http://127.0.0.1:8000/api"
    echo ""
else
    echo "✅ .env.local 文件已存在"
fi
echo ""

# 4. 启动提示
echo "🎯 准备就绪!"
echo ""
echo "快速启动命令:"
echo ""
echo "终端 1 - 启动 FastAPI 后端:"
echo "  cd fastapi_app"
echo "  uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"
echo ""
echo "终端 2 - 启动前端开发服务器:"
echo "  cd sakura-comic-vue"
echo "  npm run dev"
echo ""
echo "终端 3 - 启动 Ollama (可选):"
echo "  ollama serve"
echo ""
echo "📍 前端访问地址: http://localhost:3000"
echo "📍 后端 API 文档: http://localhost:8000/docs"
echo ""
echo "✅ 快速开始脚本完成!"
