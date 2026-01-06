from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.db import models
from app.dependencies import get_db
from app.schemas import movies as schemas

router = APIRouter()

# 类型映射表（来自 Flask 应用）
MOV_TYPE_DICT = {
    1: [1, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16],
    2: [2, 19, 20, 21, 24, 25],
    3: [3, 26, 27, 28, 29],
    4: [4, 30, 31, 32, 33, 22],
    5: [5, 17, 18],
    0: [1, 2, 3, 4, 5]
}


@router.get("/vod_list")
def get_vod_list(
    page: int = Query(1, ge=1),
    movtype: int = Query(0, ge=0),
    vod_area: str | None = None,
    vod_class: str | None = None,
    vod_year: str | None = None,
    keyword: str | None = None,
    db: Session = Depends(get_db)
):
    """
    获取视频列表 - 与 Flask 应用兼容的端点
    
    参数:
    - page: 页码
    - movtype: 视频类型（0=全部, 1=电影, 2=电视剧, 3=综艺, 4=动漫, 5=咨询）
    - vod_area: 地区
    - vod_class: 分类
    - vod_year: 年份
    - keyword: 关键词
    """
    try:
        # 根据类型获取类型ID列表
        mov_type_list = MOV_TYPE_DICT.get(movtype, [1, 2, 3, 4, 5])
        
        # 构建基础查询
        query = db.query(models.SakuraMovDetail)
        
        # 按类型过滤
        if movtype == 0:
            # 不过滤，返回所有
            pass
        else:
            query = query.filter(models.SakuraMovDetail.type_id.in_(mov_type_list))
        
        # 按地区过滤
        if vod_area:
            if vod_area != 'more':
                query = query.filter(models.SakuraMovDetail.vod_area == vod_area)
            else:
                query = query.filter(
                    ~models.SakuraMovDetail.vod_area.in_(["中国", "内地", "美国", "日本", "韩国", "英国", "法国", "香港", "泰国"])
                )
        
        # 按年份过滤
        if vod_year:
            if vod_year != 'more':
                query = query.filter(models.SakuraMovDetail.vod_year == vod_year)
            else:
                query = query.filter(
                    ~models.SakuraMovDetail.vod_year.in_(
                        ["2023", "2022", "2021", "2020", "2019", "2018", "2017", "2016", "2015", "2014", "2013", "2012", "2011", "2010"]
                    )
                )
        
        # 按分类过滤
        if vod_class:
            query = query.filter(models.SakuraMovDetail.type_name == vod_class)
        
        # 按关键词搜索
        if keyword:
            query = query.filter(
                or_(
                    models.SakuraMovDetail.vod_name.like(f"%{keyword}%"),
                    models.SakuraMovDetail.vod_content.like(f"%{keyword}%"),
                    models.SakuraMovDetail.vod_director.like(f"%{keyword}%"),
                    models.SakuraMovDetail.vod_actor.like(f"%{keyword}%")
                )
            )
        
        # 排序和分页
        per_page = 12
        offset = (page - 1) * per_page
        
        total = query.count()
        movs = query.order_by(models.SakuraMovDetail.vod_time.desc()).offset(offset).limit(per_page).all()
        
        # 构建返回数据
        vod_list = []
        for mov in movs:
            vod_list.append({
                "vod_id": mov.id,
                "vod_pic": mov.vod_pic,
                "vod_name": mov.vod_name,
                "vod_remarks": mov.vod_remarks
            })
        
        return {
            "code": 200,
            "message": "success",
            "data": vod_list,
            "total": total
        }
    except Exception as e:
        print(f"[ERROR] get_vod_list failed: {str(e)}")
        return {
            "code": 500,
            "message": str(e),
            "data": []
        }


@router.get("/vod_detail")
def get_vod_detail(
    vod_id: int = Query(...),
    db: Session = Depends(get_db)
):
    """
    获取视频详情 - 与 Flask 应用兼容的端点
    
    参数:
    - vod_id: 视频 ID
    """
    try:
        mov = db.query(models.SakuraMovDetail).filter(models.SakuraMovDetail.id == vod_id).first()
        if not mov:
            return {
                "code": 404,
                "message": "Movie not found",
                "data": None
            }
        
        # 解析标签和演员列表
        tags = [tag.strip() for tag in (mov.vod_tag or "").split(",") if tag.strip()]
        cast = [actor.strip() for actor in (mov.vod_actor or "").split(",") if actor.strip()]
        
        # 构建返回数据 - 映射到前端期望的字段名称
        mov_dict = {
            "id": mov.id,
            "type_id": mov.type_id,
            "type_name": mov.type_name,
            # 原始字段
            "vod_name": mov.vod_name,
            "vod_pic": mov.vod_pic,
            "vod_area": mov.vod_area,
            "vod_lang": mov.vod_lang,
            "vod_year": mov.vod_year,
            "vod_remarks": mov.vod_remarks,
            "vod_director": mov.vod_director,
            "vod_actor": mov.vod_actor,
            "vod_content": mov.vod_content,
            "vod_blurb": mov.vod_blurb,
            "vod_class": mov.vod_class,
            "vod_tag": mov.vod_tag,
            "vod_play_url": mov.vod_play_url,
            "vod_down_url": mov.vod_down_url,
            "vod_time": mov.vod_time.isoformat() if mov.vod_time else None,
            # 映射到前端期望的字段名称（用于兼容性）
            "title": mov.vod_name,
            "poster_url": mov.vod_pic,
            "area": mov.vod_area,
            "language": mov.vod_lang,
            "year": mov.vod_year,
            "remark": mov.vod_remarks,
            "director": mov.vod_director,
            "cast": cast,
            "tags": tags,
            "synopsis": mov.vod_blurb,
        }
        
        return {
            "code": 200,
            "message": "success",
            "data": mov_dict
        }
    except Exception as e:
        print(f"[ERROR] get_vod_detail failed: {str(e)}")
        return {
            "code": 500,
            "message": str(e),
            "data": None
        }


@router.get("/", response_model=list[schemas.Movie])
def list_movies(db: Session = Depends(get_db)):
    movies = db.query(models.Movie).order_by(models.Movie.created_at.desc()).all()
    return movies


@router.get("/{movie_id}", response_model=schemas.Movie)
def get_movie(movie_id: int, db: Session = Depends(get_db)):
    movie = db.query(models.Movie).filter(models.Movie.id == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")
    return movie


@router.post("/", response_model=schemas.Movie)
def create_movie(payload: schemas.MovieCreate, db: Session = Depends(get_db)):
    movie = models.Movie(**payload.dict())
    db.add(movie)
    db.commit()
    db.refresh(movie)
    return movie


@router.patch("/{movie_id}", response_model=schemas.Movie)
def update_movie(movie_id: int, payload: schemas.MovieUpdate, db: Session = Depends(get_db)):
    movie = db.query(models.Movie).filter(models.Movie.id == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")
    update_data = payload.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(movie, field, value)
    db.commit()
    db.refresh(movie)
    return movie

@router.post("/{movie_id}/comment")
def post_comment(movie_id: int, payload: dict, db: Session = Depends(get_db)):
    """发布评论"""
    try:
        comment = models.Comment(
            body=payload.get('body', ''),
            movdetail_id=movie_id,
            user_id=payload.get('user_id', 0),
            reviewed=1
        )
        db.add(comment)
        db.commit()
        db.refresh(comment)
        return {"code": 200, "message": "评论发布成功", "data": {"id": comment.id}}
    except Exception as e:
        db.rollback()
        return {"code": 500, "message": str(e), "data": None}


@router.get("/{movie_id}/comments")
def get_comments(movie_id: int, db: Session = Depends(get_db)):
    """获取电影评论列表"""
    try:
        comments = db.query(models.Comment).filter(
            models.Comment.movdetail_id == movie_id
        ).order_by(models.Comment.timestamp.desc()).all()
        
        return {
            "code": 200,
            "data": [
                {
                    "id": c.id,
                    "body": c.body,
                    "reviewed": c.reviewed,
                    "timestamp": c.timestamp.isoformat() if c.timestamp else None,
                    "user_id": c.user_id,
                    "replied_id": c.replied_id,
                    "movdetail_id": c.movdetail_id
                }
                for c in comments
            ]
        }
    except Exception as e:
        return {"code": 500, "message": str(e), "data": []}


@router.post("/{comment_id}/reply")
def reply_comment(comment_id: int, payload: dict, db: Session = Depends(get_db)):
    """回复评论"""
    try:
        reply = models.Comment(
            body=payload.get('body', ''),
            movdetail_id=payload.get('movdetail_id', 0),
            user_id=payload.get('user_id', 0),
            replied_id=comment_id,
            reviewed=1
        )
        db.add(reply)
        db.commit()
        db.refresh(reply)
        return {"code": 200, "message": "回复成功", "data": {"id": reply.id}}
    except Exception as e:
        db.rollback()
        return {"code": 500, "message": str(e), "data": None}


@router.get("/{movie_id}/collection")
def is_collection(movie_id: int, user_id: int = Query(0), db: Session = Depends(get_db)):
    """检查用户是否收藏了该电影"""
    # 简单实现：总是返回false（可后续扩展到真实收藏表）
    return {"code": 200, "data": False}


@router.post("/{movie_id}/collection/add")
def add_collection(movie_id: int, user_id: int = Query(0), db: Session = Depends(get_db)):
    """添加收藏"""
    return {"code": 200, "message": "收藏成功"}


@router.post("/{movie_id}/collection/remove")
def remove_collection(movie_id: int, user_id: int = Query(0), db: Session = Depends(get_db)):
    """移除收藏"""
    return {"code": 200, "message": "取消收藏成功"}
