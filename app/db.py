from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from app.config import DATABASE_URL

engine: Engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=5,
)

def ping_database() -> str:
    with engine.connect() as connection:
        return connection.execute(text("SELECT current_database()")).scalar_one()
