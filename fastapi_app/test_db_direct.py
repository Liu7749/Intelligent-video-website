"""直接测试数据库连接和查询"""
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# 使用.env中的DATABASE_URL - 注意 @ 需要编码为 %40
DATABASE_URL = "mysql+pymysql://root:2005312%40LiuLiu@127.0.0.1:3306/movie"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
db = SessionLocal()

try:
    # 测试1: 总数
    result = db.execute(text("SELECT COUNT(*) FROM sakura_movdetail"))
    total = result.scalar()
    print(f"✓ 总记录数: {total}")
    
    # 测试2: 模糊查询
    result = db.execute(text("SELECT COUNT(*) FROM sakura_movdetail WHERE vod_name LIKE :query"), {"query": "%动作%"})
    count = result.scalar()
    print(f"✓ 包含'动作'的记录数: {count}")
    
    # 测试3: 查看样例
    result = db.execute(text("SELECT id, vod_name, vod_class FROM sakura_movdetail LIMIT 3"))
    print(f"\n样例数据:")
    for row in result:
        print(f"  ID: {row[0]}, 名称: {row[1]}, 分类: {row[2]}")
    
    # 测试4: 使用ORM查询
    from app.db.models import SakuraMovDetail
    from sqlalchemy import or_
    
    query_text = "%动作%"
    candidates = (
        db.query(SakuraMovDetail)
        .filter(
            or_(
                SakuraMovDetail.vod_name.ilike(query_text),
                SakuraMovDetail.vod_blurb.ilike(query_text),
                SakuraMovDetail.vod_class.ilike(query_text),
            )
        )
        .limit(5)
        .all()
    )
    print(f"\n✓ ORM查询结果数: {len(candidates)}")
    for c in candidates:
        print(f"  ID: {c.id}, 名称: {c.vod_name}")
        
except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc()
finally:
    db.close()
