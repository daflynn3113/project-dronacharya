import os
from pathlib import Path
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy import text

# Supports local PostgreSQL or Google Cloud SQL Unix Socket / Private IP via DATABASE_URL
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://postgres:postgres@localhost:5432/dronacharya",
)

engine = create_async_engine(
    DATABASE_URL,
    echo=False,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session


async def apply_schema_ddl() -> None:
    """Executes schema.sql idempotently against Cloud SQL PostgreSQL."""
    schema_path = Path(__file__).parent / "schema.sql"
    ddl_sql = schema_path.read_text(encoding="utf-8")
    async with engine.begin() as conn:
        for statement in ddl_sql.split(";"):
            stmt = statement.strip()
            if stmt:
                await conn.execute(text(stmt))
