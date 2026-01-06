from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.common import AgentSearchRequest, AgentSearchResponse
from app.services.agent import run_agentic_search
from app.db import models

router = APIRouter()


@router.get("/test")
def test_db_connection(db: Session = Depends(get_db)):
    """测试数据库连接"""
    from app.config import get_settings
    settings = get_settings()
    
    # 隐藏密码显示配置
    db_url_safe = settings.db_url
    if "@" in db_url_safe:
        parts = db_url_safe.split("@")
        db_url_safe = f"***@{parts[-1]}"
    
    try:
        count = db.query(models.SakuraMovDetail).count()
        sample = db.query(models.SakuraMovDetail).first()
        return {
            "status": "ok",
            "db_url": db_url_safe,
            "total_movies": count,
            "sample_movie": sample.vod_name if sample else None
        }
    except Exception as e:
        return {"status": "error", "db_url": db_url_safe, "message": str(e)}


@router.post("/agent", response_model=AgentSearchResponse)
def agent_search(payload: AgentSearchRequest, db: Session = Depends(get_db)):
    print(f"[ROUTER] 收到搜索请求: query={payload.query}, top_k={payload.top_k}")
    items = run_agentic_search(query=payload.query, top_k=payload.top_k, db=db)
    print(f"[ROUTER] 返回结果数量: {len(items)}")
    return AgentSearchResponse(items=items)
