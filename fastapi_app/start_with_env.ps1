# FastAPI 启动脚本 - 自动加载环境变量
Write-Host "正在启动 FastAPI..." -ForegroundColor Green

Set-Location G:\sakura-comic\fastapi_app

# 设置环境变量
$env:DATABASE_URL = "mysql+pymysql://root:2005312%40LiuLiu@127.0.0.1:3306/movie?charset=utf8mb4"
$env:LLM_PROVIDER = "ollama"
$env:LLM_BASE_URL = "http://localhost:11434"
$env:LLM_MODEL = "gpt-oss:20b"
$env:CORS_ORIGINS = '["http://localhost:3000","http://127.0.0.1:3000"]'
$env:ADMIN_USERNAME = "admin"
$env:ADMIN_PASSWORD = "admin123"

Write-Host "环境变量已设置:" -ForegroundColor Cyan
Write-Host "  DATABASE_URL: mysql+pymysql://***@127.0.0.1:3306/movie?charset=utf8mb4"
Write-Host "  LLM_PROVIDER: $env:LLM_PROVIDER"
Write-Host "  LLM_MODEL: $env:LLM_MODEL"
Write-Host "  CORS_ORIGINS: $env:CORS_ORIGINS"
Write-Host ""

# 启动 uvicorn（使用 python -m 以避免 PATH 问题）
Write-Host "启动 uvicorn..." -ForegroundColor Green
# 开发时 Vite 可能占用 3000 并切换到 3001，这里一并放开 CORS
$origins = '["http://localhost:3000","http://127.0.0.1:3000","http://localhost:3001"]'
$env:CORS_ORIGINS = $origins
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
