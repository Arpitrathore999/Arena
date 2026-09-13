import uuid
from telegram import Update
from telegram.ext import ContextTypes
from database.db import fetch, fetchrow, execute

async def cb_3v3(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    session_id = uuid.uuid4().hex[:8]
    chat_id = update.effective_chat.id

    await execute("""
        INSERT INTO three_v_three_sessions (session_id, chat_id, status)
        VALUES ($1,$2,'lobby')
    """, session_id, chat_id)

    await q.edit_message_text(
        f"👥 *3V3 SESSION* `{session_id}`\n"
        f"Participants receive their character list in DM.\n"
        f"Use `/select <id>` here or in DM.",
        parse_mode="Markdown",
    )
    await _dm_char_list(ctx, update.effective_user.id, session_id)

async def _dm_char_list(ctx: ContextTypes.DEFAULT_TYPE, user_id: int, session_id: str):
    owned = await fetch("SELECT char_id FROM user_characters WHERE user_id=$1", user_id)
    owned_ids = {r["char_id"] for r in owned}
    all_chars = await fetch("SELECT * FROM characters WHERE enabled=TRUE ORDER BY char_id")
    lines = [f"🧙 *CHARACTER LIST* (Session `{session_id}`)\n"]
    for c in all_chars:
        mark = "✅ owned" if c["char_id"] in owned_ids else "🔒 locked"
        lines.append(f"`{c['char_id']}` — {c['name']} [{c['rarity']}] — {mark}")
    lines.append("\nUse: `/select <id>` (3 unique owned required)")
    try:
        await ctx.bot.send_message(user_id, "\n".join(lines), parse_mode="Markdown")
    except Exception:
        await ctx.bot.send_message(
            user_id if False else user_id,
            "⚠️ Please /start the bot in DM first so I can send your character list.",
        )

async def cmd_select(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """/select <id> — works in DM or group."""
    uid = update.effective_user.id
    if not ctx.args:
        return await update.message.reply_text("Usage: /select <character_id>")
    try:
        char_id = int(ctx.args[0])
    except ValueError:
        return await update.message.reply_text("Invalid character ID.")

    # Find the latest lobby session for this chat (or DM session)
    chat_id = update.effective_chat.id
    session = await fetchrow("""
        SELECT * FROM three_v_three_sessions
        WHERE chat_id=$1 AND status='lobby'
        ORDER BY created_at DESC LIMIT 1
    """, chat_id)
    if not session:
        return await update.message.reply_text("No active 3V3 session in this chat.")

    session_id = session["session_id"]

    owned = await fetchval_owned(uid, char_id)
    if not owned:
        return await update.message.reply_text("You don't own that character.")

    row = await fetchrow(
        "SELECT selections FROM three_v_three_players WHERE session_id=$1 AND user_id=$2",
        session_id, uid)
    selections = list(row["selections"]) if row else []
    if char_id in selections:
        return await update.message.reply_text("Already selected.")
    if len(selections) >= 3:
        return await update.message.reply_text("Squad already locked (3/3).")

    selections.append(char_id)
    locked = len(selections) == 3

    await execute("""
        INSERT INTO three_v_three_players (session_id,user_id,selections,locked)
        VALUES ($1,$2,$3,$4)
        ON CONFLICT (session_id,user_id) DO UPDATE
        SET selections=EXCLUDED.selections, locked=EXCLUDED.locked
    """, session_id, uid, selections, locked)

    # Compact readiness only in group
    await update.message.reply_text(
        f"✅ {update.effective_user.first_name}: {len(selections)}/3"
    )

async def fetchval_owned(uid, char_id):
    from database.db import fetchval
    return await fetchval(
        "SELECT 1 FROM user_characters WHERE user_id=$1 AND char_id=$2", uid, char_id)