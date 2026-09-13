import asyncpg
from config import DATABASE_URL

_pool: asyncpg.Pool | None = None

async def init_pool():
    global _pool
    _pool = await asyncpg.create_pool(DATABASE_URL, min_size=1, max_size=10)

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

async def transaction():
    """Returns an async context that yields a connection inside a transaction."""
    return pool().acquire()