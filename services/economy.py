from database.db import pool

async def add_currency(user_id: int, currency: str, amount: int, reason: str, ref_id: str | None = None):
    """Atomic balance change. Raises if balance would go negative."""
    assert currency in ("gold", "gems")
    async with pool().acquire() as conn:
        async with conn.transaction():
            row = await conn.fetchrow(
                f"UPDATE wallets SET {currency} = {currency} + $2, updated_at=NOW() "
                f"WHERE user_id=$1 AND {currency} + $2 >= 0 RETURNING {currency}",
                user_id, amount,
            )
            if not row:
                raise ValueError("Insufficient balance or user not found")
            await conn.execute(
                "INSERT INTO transactions (user_id,currency,amount,reason,ref_id) VALUES ($1,$2,$3,$4,$5)",
                user_id, currency, amount, reason, ref_id,
            )
            return row[currency]

async def spend_currency(user_id: int, currency: str, amount: int, reason: str, ref_id: str | None = None):
    return await add_currency(user_id, currency, -abs(amount), reason, ref_id)