from sqlalchemy import create_engine, text

from sqlalchemy.engine import URL, make_url

from sqlalchemy.orm import sessionmaker, DeclarativeBase

from backend.config import (
    DATABASE_URL as CLOUD_DATABASE_URL,
    DB_HOST,
    DB_PORT,
    DB_NAME,
    DB_USER,
    DB_PASSWORD
)


# ==========================================
# Database Connection URL
# ==========================================

if CLOUD_DATABASE_URL:

    url = make_url(CLOUD_DATABASE_URL)

    if url.drivername in ("postgres", "postgresql"):
        url = url.set(drivername="postgresql+psycopg")

    if url.drivername != "postgresql+psycopg":
        raise ValueError("Unsupported database driver.")

    # Ensure encrypted connections for Neon
    if url.host and url.host.endswith(".neon.tech"):
        if "sslmode" not in url.query:
            url = url.update_query_dict({
                "sslmode": "require"
            })

    DATABASE_URL = url

else:

    if not DB_PASSWORD:
        raise ValueError(
            "DB_PASSWORD is missing."
        )

    DATABASE_URL = URL.create(
        drivername="postgresql+psycopg",
        username=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME
    )


# ==========================================
# SQLAlchemy Engine
# ==========================================

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_size=2 if CLOUD_DATABASE_URL else 5,
    max_overflow=3 if CLOUD_DATABASE_URL else 10,
    pool_recycle=1800,
    connect_args={
        "connect_timeout": 15
    },
    echo=False
)


# ==========================================
# Database Session Factory
# ==========================================

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False
)


# ==========================================
# Database Model Base
# ==========================================

class Base(DeclarativeBase):
    pass


# ==========================================
# FastAPI Database Dependency
# ==========================================

def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()


# ==========================================
# Test Database Connectivity
# ==========================================

def test_database_connection() -> dict:

    with engine.connect() as connection:

        result = connection.execute(
            text("""
                SELECT
                    current_database() AS database_name,
                    current_user AS database_user,
                    version() AS database_version
            """)
        ).mappings().one()

        return {
            "status": "connected",
            "database_name": result["database_name"],
            "database_user": result["database_user"],
            "database_version": result["database_version"]
        }