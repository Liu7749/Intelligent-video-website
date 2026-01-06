@echo off
cd /d G:\sakura-comic\fastapi_app

REM 设置环境变量
set DATABASE_URL=mysql+pymysql://root:2005312%%40LiuLiu@127.0.0.1:3306/movie
set LLM_PROVIDER=ollama
set LLM_BASE_URL=http://localhost:11434
set LLM_MODEL=gpt-oss:20b
set APP_ENV=production

REM 启动 FastAPI
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

pause
