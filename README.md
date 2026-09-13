# PRIME X ARENA

Telegram RPG bot — Fight • Evolve • Conquer.

## Features
- Persistent PostgreSQL-backed economy, characters, weapons, inventory
- Atomic transactions (no negative balance, no duplicate purchases)
- 1v1 turn-based combat with correct-turn validation
- 3V3 session system: **full character list only via DM**, `/select` works in DM or group
- Daily rewards (once per day)
- Shop (weapons/characters/items)
- Admin panel with logging + confirmations
- Web App launcher buttons (Ludo / UNO) — implement front-end per spec Section 13–15

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill BOT_TOKEN, DATABASE_URL, OWNER_ID
python main.py
```

## Production (Railway)
1. Create Postgres plugin → copy `DATABASE_URL`.
2. Set env vars in Railway: `BOT_TOKEN`, `DATABASE_URL`, `OWNER_ID`, `WEBAPP_URL`.
3. Deploy repo; `main.py` auto-creates schema (idempotent).
4. Enable Postgres backups in Railway.

## Reliability Notes
- Schema is created at startup using `CREATE TABLE IF NOT EXISTS`.
- Every economy op runs inside a DB transaction with row-level locks (`FOR UPDATE`).
- `battles.current_turn` gates all action callbacks → no stale/duplicate turns.
- `daily_claims.last_claim_date` uniqueness → no duplicate rewards.

## Web Apps (Ludo/UNO)
Frontend + backend follow spec sections 13–15. Provide a FastAPI/Express backend at `WEBAPP_URL` that:
- Validates Telegram `initData` with HMAC using BOT_TOKEN.
- Authoritative room/move state persisted in `web_rooms` / `web_room_players` tables.
- Serves responsive HTML5 pages at `/ludo` and `/uno`.