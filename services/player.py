from database.db import fetchrow, execute

async def get_or_create_player(user) -> dict:
    uid = user.id
    row = await fetchrow("SELECT * FROM users WHERE user_id=$1", uid)
    if row:
        return dict(row)

    async with (await __import__("database.db", fromlist=["pool"]).pool().acquire()) as conn:
        async with conn.transaction():
            await conn.execute("""
                INSERT INTO users (user_id, username, first_name) VALUES ($1,$2,$3)
                ON CONFLICT (user_id) DO NOTHING
            """, uid, user.username, user.first_name)
            await conn.execute("""
                INSERT INTO wallets (user_id) VALUES ($1)
                ON CONFLICT (user_id) DO NOTHING
            """, uid)
            # starter character (Shadow = 1) + starter weapon (Desert Eagle = 1)
            await conn.execute("""
                INSERT INTO user_characters (user_id, char_id) VALUES ($1,1)
                ON CONFLICT DO NOTHING
            """, uid)
            await conn.execute("""
                INSERT INTO user_weapons (user_id, weapon_id) VALUES ($1,1)
                ON CONFLICT DO NOTHING
            """, uid)
    return dict(await fetchrow("SELECT * FROM users WHERE user_id=$1", uid))

async def get_wallet(user_id: int):
    return dict(await fetchrow("SELECT * FROM wallets WHERE user_id=$1", user_id))