@echo off
REM 樱花动漫项目 - 快速开始脚本 (Windows)
REM 用法: quick-start.bat

echo.
echo 🚀 樱花动漫项目快速开始
echo ==================================
echo.

REM 1. FastAPI 后端
echo 📦 1. 安装 FastAPI 依赖...
cd fastapi_app
pip install -r requirements.txt -q
echo ✅ FastAPI 依赖安装完成
echo.

REM 2. 前端
echo 📦 2. 安装前端依赖...
cd ..\sakura-comic-vue
call npm install
echo ✅ 前端依赖安装完成
echo.

REM 3. 配置提示
echo ⚙️ 3. 配置文件检查...
if not exist "..\fastapi_app\.env" (
    echo ⚠️ 未找到 fastapi_app\.env 文件
    echo 📝 请创建 .env 文件并配置相关环境变量
    echo 参考 DEPLOYMENT_GUIDE.md
) else (
    echo ✅ .env 文件已存在
)
echo.

if not exist ".env.local" (
    echo ⚠️ 未找到 sakura-comic-vue\.env.local 文件
    echo 📝 请创建 .env.local 文件
    echo VITE_API_BASE=http://127.0.0.1:8000/api
) else (
    echo ✅ .env.local 文件已存在
)
echo.

REM 4. 启动提示
echo 🎯 准备就绪!
echo.
echo 快速启动命令:
echo.
echo 终端 1 - 启动 FastAPI 后端:
echo   cd fastapi_app
echo   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
echo.
echo 终端 2 - 启动前端开发服务器:
echo   cd sakura-comic-vue
echo   npm run dev
echo.
echo 终端 3 - 启动 Ollama (可选):
echo   ollama serve
echo.
echo 📍 前端访问地址: http://localhost:3000
echo 📍 后端 API 文档: http://localhost:8000/docs
echo.
echo ✅ 快速开始脚本完成!
echo.
pause
