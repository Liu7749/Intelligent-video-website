from datetime import datetime

from sqlalchemy import JSON, Column, DateTime, Float, ForeignKey, Integer, String, Table, Text
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class Movie(Base):
    __tablename__ = "movies"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    poster_url = Column(String(1024))
    area = Column(String(128))
    language = Column(String(128))
    year = Column(String(32))
    remark = Column(String(255))
    director = Column(String(255))
    alias = Column(String(255))
    synopsis = Column(Text)
    cast = Column(JSON, default=list)
    tags = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# Map Flask's sakura_movdetail table
class SakuraMovDetail(Base):
    __tablename__ = "sakura_movdetail"

    id = Column(Integer, primary_key=True, index=True)
    type_id = Column(Integer, index=True)
    type_name = Column(String(20), index=True)
    vod_name = Column(String(255), index=True)
    vod_pic = Column(String(1024))
    vod_area = Column(Text)
    vod_lang = Column(Text)
    vod_year = Column(String(32))
    vod_remarks = Column(Text)
    vod_director = Column(Text)
    vod_actor = Column(Text)
    vod_content = Column(Text)
    vod_blurb = Column(Text)
    vod_class = Column(Text)
    vod_tag = Column(Text)
    vod_play_url = Column(Text)
    vod_down_url = Column(Text)
    vod_time = Column(DateTime, nullable=True)


class Comment(Base):
    __tablename__ = "sakura_comment"
    
    id = Column(Integer, primary_key=True, index=True)
    body = Column(Text)
    reviewed = Column(Integer, default=1)  # 1=已审核, 0=未审核
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    user_id = Column(Integer)
    replied_id = Column(Integer, nullable=True)
    movdetail_id = Column(Integer)


class LiveSession(Base):
    __tablename__ = "live_sessions"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    hls_url = Column(String(1024), nullable=False)
    rtmp_url = Column(String(1024))
    stream_key = Column(String(255))
    starts_at = Column(DateTime, nullable=True)
    products = relationship("Product", secondary="live_session_products", back_populates="sessions")


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    price = Column(Float, nullable=False, default=0.0)
    currency = Column(String(16), default="CNY")
    image_url = Column(String(1024))
    description = Column(Text)
    sessions = relationship("LiveSession", secondary="live_session_products", back_populates="products")


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("live_sessions.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    buyer_name = Column(String(255))
    quantity = Column(Integer, default=1)
    status = Column(String(64), default="pending")
    created_at = Column(DateTime, default=datetime.utcnow)


live_session_products = Table(
    "live_session_products",
    Base.metadata,
    Column("session_id", Integer, ForeignKey("live_sessions.id"), primary_key=True),
    Column("product_id", Integer, ForeignKey("products.id"), primary_key=True),
)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(32), default="user")
    created_at = Column(DateTime, default=datetime.utcnow)
