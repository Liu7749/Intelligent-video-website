#!/usr/bin/env python
import sys
import os

# 先设置环境变量，再导入任何模块
os.environ['DATABASE_URL'] = os.environ.get('DATABASE_URL', 'mysql+pymysql://root:2005312%40LiuLiu@127.0.0.1:3306/movie')
os.environ['LLM_PROVIDER'] = os.environ.get('LLM_PROVIDER', 'ollama')
os.environ['LLM_BASE_URL'] = os.environ.get('LLM_BASE_URL', 'http://localhost:11434')
os.environ['LLM_MODEL'] = os.environ.get('LLM_MODEL', 'gpt-oss:20b')

sys.path.insert(0, '.')

from app.db.session import SessionLocal
from app.db.models import SakuraMovDetail
from app.config import get_settings

# 打印当前配置
settings = get_settings()
print(f"📋 当前数据库配置: {settings.db_url}")

db = SessionLocal()
try:
    # 测试连接
    count = db.query(SakuraMovDetail).count()
    print(f"✅ 数据库连接成功！sakura_movdetail 表中有 {count} 部电影")
    
    # 查询包含"科幻"的电影
    results = db.query(SakuraMovDetail).filter(
        SakuraMovDetail.vod_class.ilike('%科幻%')
    ).limit(5).all()
    
    print(f"\n✅ 包含'科幻'标签的电影数: {len(results)}")
    for movie in results:
        print(f"  - {movie.vod_name} (ID: {movie.id})")
    
    # 查询任意5部电影
    all_movies = db.query(SakuraMovDetail).limit(5).all()
    print(f"\n✅ 随机查询5部电影:")
    for movie in all_movies:
        print(f"  - {movie.vod_name} (ID: {movie.id}, 分类: {movie.type_name})")
        
except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc()
finally:
    db.close()
