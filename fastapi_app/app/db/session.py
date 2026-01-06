from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config import get_settings

settings = get_settings()
db_url = settings.db_url
connect_args = {"check_same_thread": False} if db_url.startswith("sqlite") else {"charset": "utf8mb4"}
engine = create_engine(
    db_url, 
    future=True, 
    connect_args=connect_args,
    pool_pre_ping=True,
    echo=False
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)
