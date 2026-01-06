#!/usr/bin/env python
"""
FastAPI 启动脚本 - 解决导入路径问题
"""
import sys
import subprocess
from pathlib import Path

# 确保我们在正确的目录
fastapi_app_dir = Path(__file__).parent / "fastapi_app"
sys.path.insert(0, str(fastapi_app_dir))

if __name__ == "__main__":
    # 切换到 fastapi_app 目录
    import os
    os.chdir(fastapi_app_dir)
    
    # 直接导入并运行 uvicorn
    import uvicorn
    
    # 启动 FastAPI 服务器
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )
