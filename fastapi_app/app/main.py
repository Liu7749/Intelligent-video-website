import sys
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# 支持两种导入方式：绝对导入和相对导入
try:
    from app.config import get_settings
    from app.middleware import RateLimiterMiddleware
    from app.routers import admin, commerce, health, live, movies, qa, search_agent
    from app.db.init_db import init_db
except ImportError:
    # 添加父目录到 PYTHONPATH
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from app.config import get_settings
    from app.middleware import RateLimiterMiddleware
    from app.routers import admin, commerce, health, live, movies, qa, search_agent
    from app.db.init_db import init_db


def create_app() -> FastAPI:
    app = FastAPI(title="Sakura Comic BFF", version="0.1.0")

    settings = get_settings()
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(RateLimiterMiddleware, max_requests=settings.rate_limit_per_minute, window_seconds=60)

    # Routers
    app.include_router(health.router, prefix="/api")
    app.include_router(movies.router, prefix="/api/movies", tags=["movies"])
    app.include_router(qa.router, prefix="/api/movies", tags=["qa"])
    app.include_router(search_agent.router, prefix="/api/search", tags=["search"])
    app.include_router(live.router, prefix="/api/live", tags=["live"])
    app.include_router(commerce.router, prefix="/api/commerce", tags=["commerce"])
    app.include_router(admin.router, prefix="/api/admin", tags=["admin"])

    @app.on_event("startup")
    async def _startup():
        try:
            init_db()
        except Exception as e:
            print(f"[WARNING] Database initialization failed: {str(e)}")
            print("Application will continue with limited functionality")

    return app


app = create_app()
