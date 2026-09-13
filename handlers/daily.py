from datetime import date
from telegram import Update
from telegram.ext import ContextTypes
from database.db import fetchrow, pool

async def cb_daily(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    uid = update.effective_user.id
    today = date.today()

    async with pool().acquire() as conn:
        async with conn.transaction():
            row = await conn.fetchrow(
                "SELECT * FROM daily_claims WHERE user_id=$1 FOR UPDATE", uid)
            if row and row["last_claim_date"] == today:
                return await q.answer("Already claimed today!", show_alert=True)

            streak = (row["streak"] + 1) if row and (today - row["last_claim_date"]).days == 1 else 1
            reward = 100 + streak * 25

            await conn.execute("""
                INSERT INTO daily_claims (user_id, last_claim_date, streak)
                VALUES ($1,$2,$3)
                ON CONFLICT (user_id) DO UPDATE
                SET last_claim_date=EXCLUDED.last_claim_date, streak=EXCLUDED.streak
            """, uid, today, streak)

            await conn.execute(
                "UPDATE wallets SET gold = gold + $2 WHERE user_id=$1", uid, reward)
            await conn.execute(
                "INSERT INTO transactions (user_id,currency,amount,reason) "
                "VALUES ($1,'gold',$2,'daily_reward')", uid, reward)

    await q.answer()
    await q.edit_message_text(
        f"🎁 *DAILY REWARD*\nStreak: {streak} days\n+{reward} 💰",
        parse_mode="Markdown",
    )