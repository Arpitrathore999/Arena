import os
from urllib.parse import quote_plus

import asyncpg
from config import DATABASE_URL

_pool: asyncpg.Pool | None = None


def _get_database_url() -> str:
    """Get a PostgreSQL URL from DATABASE_URL or Railway's PG* variables."""
    url = (DATABASE_URL or os.getenv("DATABASE_URL") or "").strip()
    if url:
        # asyncpg accepts both postgres:// and postgresql:// schemes.
        if url.startswith("postgres://"):
            url = "postgresql://" + url[len("postgres://"):]
        return url

    # Railway/PostgreSQL can expose these variables instead of a single URL.
    host = (os.getenv("PGHOST") or os.getenv("POSTGRES_HOST") or "").strip()
    port = (os.getenv("PGPORT") or os.getenv("POSTGRES_PORT") or "5432").strip()
    user = os.getenv("PGUSER") or os.getenv("POSTGRES_USER") or ""
    password = os.getenv("PGPASSWORD") or os.getenv("POSTGRES_PASSWORD") or ""
    database = os.getenv("PGDATABASE") or os.getenv("POSTGRES_DB") or ""

    if host and user and database:
        return (
            f"postgresql://{quote_plus(user)}:{quote_plus(password)}"
            f"@{host}:{port}/{quote_plus(database)}"
        )

    raise RuntimeError(
        "PostgreSQL connection is not configured. Set DATABASE_URL in the "
        "Arena service (Railway variable reference to Postgres.DATABASE_URL), "
        "or provide PGHOST, PGPORT, PGUSER, PGPASSWORD and PGDATABASE."
    )


async def init_pool():
    global _pool
    if _pool is not None:
        return

    database_url = _get_database_url()
    _pool = await asyncpg.create_pool(database_url, min_size=1, max_size=10)


async def close_pool():
    global _pool
    if _pool:
        await _pool.close()
        _pool = None


def pool() -> asyncpg.Pool:
    assert _pool is not None, "DB pool not initialized"
    return _pool


async def fetch(query: str, *args):
    async with pool().acquire() as conn:
        return await conn.fetch(query, *args)


async def fetchrow(query: str, *args):
    async with pool().acquire() as conn:
        return await conn.fetchrow(query, *args)


async def fetchval(query: str, *args):
    async with pool().acquire() as conn:
        return await conn.fetchval(query, *args)


async def execute(query: str, *args):
    async with pool().acquire() as conn:
        return await conn.execute(query, *args)


def transaction():
    """Return the pool acquire context manager for transaction use."""
    return pool().acquire()
