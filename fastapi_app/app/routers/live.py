from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session

from app.db import models
from app.dependencies import get_db
from app.schemas.common import LiveSession, Order, OrderCreate, Product
from app.schemas.live import LiveSessionCreate, LiveSessionDetail, LiveSessionUpdate
from app.services.stream import StreamStatus, get_stream_manager, get_obs_integration

router = APIRouter()

# Global stream managers
_stream_managers: dict[int, object] = {}


class ConnectionManager:
    def __init__(self):
        self.active: dict[int, list[WebSocket]] = {}

    async def connect(self, session_id: int, websocket: WebSocket):
        await websocket.accept()
        self.active.setdefault(session_id, []).append(websocket)

    def disconnect(self, session_id: int, websocket: WebSocket):
        conns = self.active.get(session_id, [])
        if websocket in conns:
            conns.remove(websocket)

    async def broadcast(self, session_id: int, message: dict):
        conns = self.active.get(session_id, [])
        for ws in list(conns):
            try:
                await ws.send_json(message)
            except Exception:
                self.disconnect(session_id, ws)


manager = ConnectionManager()


@router.get("/", response_model=list[LiveSession])
def list_live_sessions(db: Session = Depends(get_db)):
    sessions = db.query(models.LiveSession).all()
    return sessions


@router.post("/", response_model=LiveSession)
def create_live_session(payload: LiveSessionCreate, db: Session = Depends(get_db)):
    session = models.LiveSession(
        title=payload.title,
        hls_url=payload.hls_url,
        rtmp_url=payload.rtmp_url,
        stream_key=payload.stream_key,
        starts_at=payload.starts_at,
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


@router.get("/{session_id}", response_model=LiveSessionDetail)
def get_live_session(session_id: int, db: Session = Depends(get_db)):
    session = db.query(models.LiveSession).filter(models.LiveSession.id == session_id).first()
    if not session:
        print(f"[LIVE] 未找到直播会话: {session_id}")
        raise HTTPException(status_code=404, detail="Live session not found")
    
    print(f"[LIVE] 获取直播会话: id={session.id}, title={session.title}, hls_url={session.hls_url}")
    
    product_ids = [p.id for p in session.products]
    result = LiveSessionDetail(
        id=session.id,
        title=session.title or "未命名直播",
        hls_url=session.hls_url,
        rtmp_url=session.rtmp_url,
        stream_key=session.stream_key,
        starts_at=session.starts_at,
        products=product_ids,
    )
    print(f"[LIVE] 返回结果: {result}")
    return result


@router.patch("/{session_id}", response_model=LiveSessionDetail)
def update_live_session(session_id: int, payload: LiveSessionUpdate, db: Session = Depends(get_db)):
    session = db.query(models.LiveSession).filter(models.LiveSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Live session not found")
    update_data = payload.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(session, field, value)
    db.commit()
    db.refresh(session)
    product_ids = [p.id for p in session.products]
    return LiveSessionDetail(
        id=session.id,
        title=session.title,
        hls_url=session.hls_url,
        rtmp_url=session.rtmp_url,
        stream_key=session.stream_key,
        starts_at=session.starts_at,
        products=product_ids,
    )


@router.delete("/{session_id}")
def delete_live_session(session_id: int, db: Session = Depends(get_db)):
    """删除直播会话"""
    session = db.query(models.LiveSession).filter(models.LiveSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Live session not found")
    db.delete(session)
    db.commit()
    return {"code": 200, "message": "Live session deleted successfully"}


@router.get("/{session_id}/products", response_model=list[Product])
def list_live_products(session_id: int, db: Session = Depends(get_db)):
    session = db.query(models.LiveSession).filter(models.LiveSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Live session not found")
    return session.products


@router.post("/{session_id}/orders", response_model=Order)
def create_order(session_id: int, payload: OrderCreate, db: Session = Depends(get_db)):
    session = db.query(models.LiveSession).filter(models.LiveSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Live session not found")
    product = db.query(models.Product).filter(models.Product.id == payload.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    order = models.Order(
        session_id=session_id,
        product_id=payload.product_id,
        quantity=payload.quantity,
        buyer_name=payload.buyer_name,
        status="pending",
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return order


@router.post("/{session_id}/stream/start")
def start_stream(session_id: int, db: Session = Depends(get_db)):
    """Start RTMP to HLS streaming for a session."""
    session = db.query(models.LiveSession).filter(models.LiveSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Live session not found")
    
    try:
        stream_mgr = get_stream_manager()
        if stream_mgr.start_streaming(session.rtmp_url, session.stream_key):
            _stream_managers[session_id] = stream_mgr
            return {"message": "Stream started", "status": "active"}
        else:
            raise HTTPException(status_code=500, detail="Failed to start stream")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{session_id}/stream/stop")
def stop_stream(session_id: int):
    """Stop streaming for a session."""
    stream_mgr = _stream_managers.get(session_id)
    if not stream_mgr:
        raise HTTPException(status_code=404, detail="Stream not found")
    
    if stream_mgr.stop_streaming():
        del _stream_managers[session_id]
        return {"message": "Stream stopped"}
    else:
        raise HTTPException(status_code=500, detail="Failed to stop stream")


@router.get("/{session_id}/stream/status")
def get_stream_status(session_id: int):
    """Get streaming status."""
    stream_mgr = _stream_managers.get(session_id)
    if not stream_mgr:
        return {"status": "idle"}
    
    return stream_mgr.get_status()


@router.websocket("/{session_id}/ws")
async def live_chat(session_id: int, websocket: WebSocket):
    await manager.connect(session_id, websocket)
    try:
        while True:
            data = await websocket.receive_json()
            await manager.broadcast(session_id, {"session_id": session_id, **data})
    except WebSocketDisconnect:
        manager.disconnect(session_id, websocket)
