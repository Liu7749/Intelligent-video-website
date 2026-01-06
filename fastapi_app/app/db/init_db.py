from app.config import get_settings
from app.core.security import get_password_hash
from app.db.models import Base, User
from app.db.session import SessionLocal, engine


def init_db() -> None:
    try:
        Base.metadata.create_all(bind=engine)
    except Exception as e:
        import logging
        logging.warning(f"Failed to initialize database: {e}")
    _seed_admin()


def _seed_admin() -> None:
    settings = get_settings()
    if not settings.admin_username or not settings.admin_password:
        return
    db = SessionLocal()
    try:
        existing = db.query(User).filter(User.username == settings.admin_username).first()
        if existing:
            return
        try:
            user = User(
                username=settings.admin_username,
                hashed_password=get_password_hash(settings.admin_password),
                role="admin",
            )
            db.add(user)
            db.commit()
        except Exception as e:
            # If password hashing fails, just skip admin creation
            db.rollback()
    finally:
        db.close()
