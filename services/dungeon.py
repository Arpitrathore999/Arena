import uuid
import random
from database.db import execute, fetchrow

ROOM_TYPES = ["ENEMY", "TREASURE", "MYSTERY", "TRAP", "MERCHANT", "MINI-BOSS"]


async def start_run(uid):
    run_id = uuid.uuid4().hex[:10]
    room = random.choice(ROOM_TYPES)
    await execute(
        "INSERT INTO dungeon_runs (run_id, user_id, room_index, room_type) VALUES ($1,$2,0,$3)",
        run_id, uid, room,
    )
    return run_id, room


async def get_run(run_id):
    return await fetchrow("SELECT * FROM dungeon_runs WHERE run_id=$1", run_id)