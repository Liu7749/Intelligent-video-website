#!/usr/bin/env python
import sys
sys.path.insert(0, '.')

from app.config import get_settings
from app.db.session import SessionLocal, engine

settings = get_settings()
print(f"📋 FastAPI 数据库配置:")
print(f"  DATABASE_URL: {settings.db_url}")
print(f"  Engine: {engine}")

db = SessionLocal()
try:
    # 查看数据库中有哪些表
    from sqlalchemy import inspect
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    print(f"\n📊 数据库中的表:")
    for table in tables:
        print(f"  - {table}")
    
    # 查看 sakura_movdetail 表的行数
    if 'sakura_movdetail' in tables:
        result = db.execute("SELECT COUNT(*) as cnt FROM sakura_movdetail")
        row = result.fetchone()
        print(f"\n✅ sakura_movdetail 表中有 {row[0]} 行数据")
    else:
        print(f"\n❌ sakura_movdetail 表不存在！")
        print(f"  可用的表: {tables}")
    
except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc()
finally:
    db.close()
