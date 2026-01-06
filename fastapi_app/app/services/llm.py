from typing import Tuple

import httpx
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import models


def _format_movie_context(movie: models.Movie) -> str:
    cast = ", ".join(movie.cast or []) if movie.cast else "Unknown"
    tags = ", ".join(movie.tags or []) if movie.tags else "Unknown"
    synopsis = movie.synopsis or "No synopsis available"
    director = movie.director or "Unknown"
    area = movie.area or "Unknown"
    year = movie.year or "Unknown"
    return f"Title: {movie.title}\nYear: {year}\nArea: {area}\nDirector: {director}\nGenre/Tags: {tags}\nCast: {cast}\nSynopsis: {synopsis}"


def _fallback_answer(movie: models.Movie, question: str) -> str:
    context = _format_movie_context(movie)
    return f"(offline) Based on stored metadata, here is what we know:\n{context}\nQuestion: {question}\nI recommend checking the cast/tags above for details."


def answer_movie_question(movie_id: int, question: str, db: Session) -> Tuple[str, list[str]]:
    print(f"[LLM] 收到问答请求: movie_id={movie_id}, question={question}")
    
    # Query from SakuraMovDetail table (actual data source) - 使用 id 而不是 vod_id
    sakura_movie = db.query(models.SakuraMovDetail).filter(models.SakuraMovDetail.id == movie_id).first()
    if not sakura_movie:
        print(f"[LLM] 未找到电影 ID: {movie_id}")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Movie not found")
    
    print(f"[LLM] 找到电影: {sakura_movie.vod_name}")
    
    # Convert to Movie object for compatibility
    movie = models.Movie(
        id=sakura_movie.id,
        title=sakura_movie.vod_name or "",
        poster_url=sakura_movie.vod_pic,
        area=sakura_movie.vod_area,
        year=sakura_movie.vod_year,
        director=sakura_movie.vod_director,
        cast=[c.strip() for c in (sakura_movie.vod_actor or "").split(",") if c.strip()],
        tags=[t.strip() for t in (sakura_movie.vod_tag or "").split(",") if t.strip()],
        synopsis=sakura_movie.vod_blurb or ""
    )

    settings = get_settings()
    if not settings.llm_base_url:
        print(f"[LLM] LLM服务未配置，使用 fallback")
        return _fallback_answer(movie, question), [f"movie:{movie.id}"]

    print(f"[LLM] 使用 LLM: provider={settings.llm_provider}, model={settings.llm_model}, base_url={settings.llm_base_url}")
    
    prompt = (
        "You are a helpful movie assistant. Ground every answer ONLY on the provided context. "
        "If the answer is not in context, say you do not know. Be concise."
    )
    user_content = f"Context:\n{_format_movie_context(movie)}\n\nQuestion: {question}"

    try:
        with httpx.Client(base_url=settings.llm_base_url, timeout=15.0) as client:
            if settings.llm_provider.lower() == "ollama":
                print(f"[LLM] 调用 Ollama API...")
                resp = client.post(
                    "/api/chat",
                    json={
                        "model": settings.llm_model,
                        "messages": [
                            {"role": "system", "content": prompt},
                            {"role": "user", "content": user_content},
                        ],
                        "stream": False,
                        "options": {"temperature": 0.2},
                    },
                )
                resp.raise_for_status()
                data = resp.json()
                print(f"[LLM] Ollama 响应: {data}")
                answer = (
                    data.get("message", {})
                    .get("content", "")
                    .strip()
                )
            else:
                print(f"[LLM] 调用 OpenAI 兼容 API...")
                resp = client.post(
                    "/v1/chat/completions",
                    json={
                        "model": settings.llm_model,
                        "messages": [
                            {"role": "system", "content": prompt},
                            {"role": "user", "content": user_content},
                        ],
                        "temperature": 0.2,
                    },
                    headers={"Authorization": f"Bearer {settings.llm_api_key}"} if settings.llm_api_key else None,
                )
                resp.raise_for_status()
                data = resp.json()
                answer = (
                    data.get("choices", [{}])[0]
                    .get("message", {})
                    .get("content", "")
                    .strip()
                )
            if not answer:
                print(f"[LLM] LLM 返回空回答，使用 fallback")
                answer = _fallback_answer(movie, question)
            else:
                print(f"[LLM] LLM 回答: {answer[:100]}...")
    except Exception as e:  # noqa: BLE001 safe fallback
        print(f"[LLM] LLM 调用失败: {e}")
        import traceback
        traceback.print_exc()
        answer = _fallback_answer(movie, question)

    sources: list[str] = [f"movie:{movie.id}"]
    print(f"[LLM] 返回答案，长度: {len(answer)}")
    return answer, sources
