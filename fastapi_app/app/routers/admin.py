from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import create_access_token, verify_password, get_password_hash
from app.db import models
from app.dependencies import get_current_admin, get_db, get_current_user
from app.schemas.admin import LoginRequest, TokenResponse, User, UserCreate

router = APIRouter()


@router.post("/register", response_model=User)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    print(f"[ADMIN] register attempt user={payload.username}")
    existing = db.query(models.User).filter(models.User.username == payload.username).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already exists")
    user = models.User(
        username=payload.username,
        hashed_password=get_password_hash(payload.password),
        role=payload.role
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    print(f"[ADMIN] register success id={user.id}")
    return user


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    print(f"[ADMIN] login attempt user={payload.username}")
    user = db.query(models.User).filter(models.User.username == payload.username).first()
    if not user:
        print("[ADMIN] user not found")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    if not verify_password(payload.password, user.hashed_password):
        print("[ADMIN] password verify failed")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    print(f"[ADMIN] login success id={user.id}")
    token = create_access_token({"sub": str(user.id)}, expires_delta=timedelta(minutes=60))
    return TokenResponse(access_token=token)


@router.get("/user", response_model=User)
def get_user(current_user: models.User = Depends(get_current_user)):
    return current_user


@router.get("/users", response_model=list[User])
def list_users(db: Session = Depends(get_db), _admin=Depends(get_current_admin)):
    users = db.query(models.User).all()
    return users


@router.post("/users", response_model=User)
def create_user(payload: UserCreate, db: Session = Depends(get_db), _admin=Depends(get_current_admin)):
    existing = db.query(models.User).filter(models.User.username == payload.username).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already exists")
    user = models.User(username=payload.username, hashed_password=get_password_hash(payload.password), role=payload.role)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.get("/vods")
def list_vods(
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db),
    _admin=Depends(get_current_admin)
):
    """获取视频列表（管理后台）"""
    offset = (page - 1) * page_size
    total = db.query(models.SakuraMovDetail).count()
    vods = db.query(models.SakuraMovDetail).offset(offset).limit(page_size).all()
    
    # 前端期望的格式：{code: 200, data: [...]}
    return {
        "code": 200,
        "message": "success",
        "data": [
            {
                "id": v.id,
                "vod_name": v.vod_name,
                "vod_pic": v.vod_pic,
                "type_name": v.type_name,
                "vod_year": v.vod_year,
                "vod_area": v.vod_area,
                "vod_remarks": v.vod_remarks,
                "vod_time": v.vod_time.isoformat() if v.vod_time else None,
            }
            for v in vods
        ],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.delete("/vods/{vod_id}")
def delete_vod(vod_id: int, db: Session = Depends(get_db), _admin=Depends(get_current_admin)):
    """删除视频"""
    vod = db.query(models.SakuraMovDetail).filter(models.SakuraMovDetail.id == vod_id).first()
    if not vod:
        raise HTTPException(status_code=404, detail="Video not found")
    db.delete(vod)
    db.commit()
    return {"code": 200, "message": "Deleted successfully"}


@router.get("/comments")
def list_comments(
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db),
    _admin=Depends(get_current_admin)
):
    """获取评论列表（管理后台）"""
    offset = (page - 1) * page_size
    total = db.query(models.Comment).count()
    comments = db.query(models.Comment).order_by(models.Comment.timestamp.desc()).offset(offset).limit(page_size).all()
    
    # 前端期望的格式：{code: 200, data: [...]}
    return {
        "code": 200,
        "message": "success",
        "data": [
            {
                "id": c.id,
                "body": c.body,
                "reviewed": c.reviewed,
                "timestamp": c.timestamp.isoformat() if c.timestamp else None,
                "user_id": c.user_id,
                "movdetail_id": c.movdetail_id,
            }
            for c in comments
        ],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.delete("/comments/{comment_id}")
def delete_comment(comment_id: int, db: Session = Depends(get_db), _admin=Depends(get_current_admin)):
    """删除评论"""
    comment = db.query(models.Comment).filter(models.Comment.id == comment_id).first()
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    db.delete(comment)
    db.commit()
    return {"code": 200, "message": "Deleted successfully"}


@router.put("/comments/{comment_id}/review")
def review_comment(comment_id: int, db: Session = Depends(get_db), _admin=Depends(get_current_admin)):
    """审核评论"""
    comment = db.query(models.Comment).filter(models.Comment.id == comment_id).first()
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    comment.reviewed = 1
    db.commit()
    return {"code": 200, "message": "Comment reviewed"}


@router.post("/init/live_session")
def init_live_session(db: Session = Depends(get_db), _admin=Depends(get_current_admin)):
    """初始化测试直播会话"""
    from datetime import datetime
    
    # 检查是否已存在直播会话
    existing = db.query(models.LiveSession).first()
    if existing:
        return {
            "code": 200,
            "message": "Live sessions already exist",
            "data": {"id": existing.id, "title": existing.title}
        }
    
    # 创建测试直播会话
    live_session = models.LiveSession(
        title="测试直播间",
        hls_url="https://test-streams.mux.dev/x36xhzz/x36xhzz.m3u8",
        rtmp_url="rtmp://live.example.com/live",
        stream_key="test_stream_key",
        starts_at=datetime.utcnow()
    )
    db.add(live_session)
    db.commit()
    db.refresh(live_session)
    
    print(f"[ADMIN] 创建直播会话: id={live_session.id}, title={live_session.title}")
    
    return {
        "code": 200,
        "message": "Live session created",
        "data": {
            "id": live_session.id,
            "title": live_session.title,
            "hls_url": live_session.hls_url
        }
    }
