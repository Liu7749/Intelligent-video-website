from difflib import SequenceMatcher

import httpx
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import models
from app.db.vector_store import VectorStore
from app.schemas.common import AgentSearchItem


def _score_movie(movie: models.Movie, query: str) -> float:
    text_blob = " ".join([
        movie.title or "",
        movie.synopsis or "",
        " ".join(movie.tags or []),
        " ".join(movie.cast or []),
    ])
    if not text_blob:
        return 0.0
    return SequenceMatcher(None, query.lower(), text_blob.lower()).ratio()


def _llm_reason(settings, movies: list[models.Movie], query: str) -> dict[int, str]:
    if not settings.llm_base_url:
        return {}
    if not movies:
        return {}
    context_lines = []
    for m in movies[:5]:
        context_lines.append(
            f"ID:{m.id} Title:{m.title} Tags:{', '.join(m.tags or [])} Cast:{', '.join(m.cast or [])} Synopsis:{(m.synopsis or '')[:240]}"
        )
    user_content = "\n".join(context_lines) + f"\nUser intent: {query}\nProvide a one-line reason per movie ID."
    try:
        with httpx.Client(base_url=settings.llm_base_url, timeout=12.0) as client:
            if settings.llm_provider.lower() == "ollama":
                resp = client.post(
                    "/api/chat",
                    json={
                        "model": settings.llm_model,
                        "messages": [
                            {"role": "system", "content": "Give concise recommendations mapped by movie ID."},
                            {"role": "user", "content": user_content},
                        ],
                        "stream": False,
                        "options": {"temperature": 0.3},
                    },
                )
                resp.raise_for_status()
                text = resp.json().get("message", {}).get("content", "")
            else:
                resp = client.post(
                    "/v1/chat/completions",
                    json={
                        "model": settings.llm_model,
                        "messages": [
                            {"role": "system", "content": "Give concise recommendations mapped by movie ID."},
                            {"role": "user", "content": user_content},
                        ],
                        "temperature": 0.3,
                    },
                    headers={"Authorization": f"Bearer {settings.llm_api_key}"} if settings.llm_api_key else None,
                )
                resp.raise_for_status()
                text = resp.json().get("choices", [{}])[0].get("message", {}).get("content", "")

            reasons = {}
            for line in text.splitlines():
                if ":" in line:
                    try:
                        left, right = line.split(":", 1)
                        movie_id = int(left.strip().lstrip("ID").strip())
                        reasons[movie_id] = right.strip()
                    except Exception:
                        continue
            return reasons
    except Exception:
        return {}


def run_agentic_search(query: str, top_k: int, db: Session) -> list[AgentSearchItem]:
    settings = get_settings()
    items: list[AgentSearchItem] = []

    like_query = f"%{query}%"
    # 查询 Flask 的 sakura_movdetail 表
    print(f"[DEBUG] 搜索关键词: {query}")
    candidates = (
        db.query(models.SakuraMovDetail)
        .filter(
            or_(
                models.SakuraMovDetail.vod_name.ilike(like_query),
                models.SakuraMovDetail.vod_blurb.ilike(like_query),
                models.SakuraMovDetail.vod_class.ilike(like_query),
            )
        )
        .all()
    )
    print(f"[DEBUG] 查询到候选数量: {len(candidates)}")
    if not candidates:
        print(f"[DEBUG] 未找到匹配数据，使用 fallback 查询前200条")
        candidates = db.query(models.SakuraMovDetail).limit(200).all()
        print(f"[DEBUG] Fallback 查询结果: {len(candidates)}")

    # 转换为 Movie 对象以兼容现有代码
    scored = []
    print(f"[DEBUG] 开始转换和评分...")
    for m in candidates:
        try:
            movie = models.Movie(
                id=m.id,
                title=m.vod_name or "",
                poster_url=m.vod_pic,
                area=m.vod_area,
                language=m.vod_lang,
                year=m.vod_year or "",  # 使用 vod_year
                director=m.vod_director,
                synopsis=m.vod_blurb,
                cast=[actor.strip() for actor in (m.vod_actor or "").split(",") if actor.strip()],
                tags=[tag.strip() for tag in (m.vod_tag or "").split(",") if tag.strip()],
            )
            score = _score_movie(movie, query)
            scored.append((movie, score))
        except Exception as e:
            print(f"[DEBUG] 转换电影 {m.id} 时出错: {e}")
            continue
    
    print(f"[DEBUG] 成功转换 {len(scored)} 部电影")

    scored.sort(key=lambda x: x[1], reverse=True)
    reasons = _llm_reason(settings, [m for m, _ in scored[: top_k * 2]], query)

    seen = set()
    for movie, score in scored:
        if movie.id in seen:
            continue
        seen.add(movie.id)
        reason = reasons.get(movie.id) or f"匹配度 {score:.2f}"
        items.append(AgentSearchItem(movie_id=movie.id, title=movie.title, reason=reason))
        if len(items) >= top_k:
            break

    print(f"[DEBUG] 最终返回 {len(items)} 个结果")
    return items
