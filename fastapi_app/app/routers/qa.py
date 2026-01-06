from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.common import QARequest, QAResponse
from app.services.llm import answer_movie_question

router = APIRouter()


@router.post("/{movie_id}/qa", response_model=QAResponse)
def movie_qa(movie_id: int, payload: QARequest, db: Session = Depends(get_db)):
    print(f"[QA Router] 收到问答请求: movie_id={movie_id}, question={payload.question}")
    try:
        answer, sources = answer_movie_question(movie_id=movie_id, question=payload.question, db=db)
        print(f"[QA Router] 返回答案，长度: {len(answer)}")
        return QAResponse(answer=answer, sources=sources)
    except Exception as e:
        print(f"[QA Router] 问答失败: {e}")
        raise
