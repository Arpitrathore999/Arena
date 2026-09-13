import uuid, random
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from database.db import fetchrow, fetch, execute, pool

# ---------- Challenge flow ----------
async def cb_arena(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("🎯 Challenge Player", callback_data="arena:challenge")],
        [InlineKeyboardButton("🌐 Public Battle", callback_data="arena:public")],
        [InlineKeyboardButton("👥 3V3", callback_data="arena:3v3")],
        [InlineKeyboardButton("🏠 Home", callback_data="nav:home")],
    ])
    await q.edit_message_text("⚔️ *ARENA*\nChoose your battle mode:",
                              parse_mode="Markdown", reply_markup=kb)

async def cb_challenge(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer("Reply to any user with /challenge to send a 1v1 invite.",
                   show_alert=True)

async def cmd_challenge(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Usage: reply to opponent with /challenge"""
    msg = update.message
    if not msg.reply_to_message:
        return await msg.reply_text("Reply to an opponent's message with /challenge.")
    challenger = update.effective_user
    opponent = msg.reply_to_message.from_user
    if opponent.id == challenger.id or opponent.is_bot:
        return await msg.reply_text("Invalid opponent.")

    battle_id = uuid.uuid4().hex[:10]
    await execute("""
        INSERT INTO battles (battle_id, challenger_id, opponent_id, status)
        VALUES ($1,$2,$3,'pending')
    """, battle_id, challenger.id, opponent.id)

    kb = InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Accept", callback_data=f"battle:accept:{battle_id}"),
        InlineKeyboardButton("❌ Decline", callback_data=f"battle:decline:{battle_id}"),
    ]])
    await msg.reply_text(
        f"⚔️ *CHALLENGE*\n{challenger.first_name} challenges {opponent.first_name}!",
        parse_mode="Markdown", reply_markup=kb,
    )

async def cb_battle_accept(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    _, _, battle_id = q.data.split(":")
    uid = update.effective_user.id
    row = await fetchrow("SELECT * FROM battles WHERE battle_id=$1", battle_id)
    if not row or row["status"] != "pending":
        return await q.answer("Battle unavailable.", show_alert=True)
    if uid != row["opponent_id"]:
        return await q.answer("Not your challenge.", show_alert=True)

    # Pick default characters for both players (first owned)
    ch_a = await fetchrow("SELECT char_id FROM user_characters WHERE user_id=$1 ORDER BY char_id LIMIT 1",
                          row["challenger_id"])
    ch_b = await fetchrow("SELECT char_id FROM user_characters WHERE user_id=$1 ORDER BY char_id LIMIT 1",
                          row["opponent_id"])
    if not ch_a or not ch_b:
        return await q.answer("Both players need a character.", show_alert=True)

    state = {
        "challenger": {"hp": 1000, "max_hp": 1000, "shield": 50, "char": ch_a["char_id"]},
        "opponent":   {"hp": 1000, "max_hp": 1000, "shield": 50, "char": ch_b["char_id"]},
    }
    await execute("""
        UPDATE battles SET status='active', current_turn=$2, state=$3::jsonb, updated_at=NOW()
        WHERE battle_id=$1
    """, battle_id, row["challenger_id"], __import__("json").dumps(state))

    await q.edit_message_text(
        f"⚔️ *BATTLE STARTED*\nBattle ID: `{battle_id}`\n"
        f"Turn: {row['challenger_id']}",
        parse_mode="Markdown",
        reply_markup=_battle_kb(battle_id),
    )

def _battle_kb(battle_id: str):
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("🗡 Attack", callback_data=f"act:attack:{battle_id}"),
        InlineKeyboardButton("✨ Ability", callback_data=f"act:ability:{battle_id}"),
        InlineKeyboardButton("🛡 Defend", callback_data=f"act:defend:{battle_id}"),
        InlineKeyboardButton("💊 Heal", callback_data=f"act:heal:{battle_id}"),
    ]])

async def cb_battle_action(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    import json
    q = update.callback_query
    _, action, battle_id = q.data.split(":")
    uid = update.effective_user.id

    async with pool().acquire() as conn:
        async with conn.transaction():
            row = await conn.fetchrow(
                "SELECT * FROM battles WHERE battle_id=$1 FOR UPDATE", battle_id
            )
            if not row or row["status"] != "active":
                return await q.answer("Battle inactive.", show_alert=True)
            if uid != row["current_turn"]:
                return await q.answer("Not your turn.", show_alert=True)

            state = json.loads(row["state"])
            is_challenger = uid == row["challenger_id"]
            attacker_key = "challenger" if is_challenger else "opponent"
            defender_key = "opponent" if is_challenger else "challenger"
            attacker = state[attacker_key]
            defender = state[defender_key]

            dmg = 0
            if action == "attack":
                dmg = random.randint(80, 140)
            elif action == "ability":
                dmg = random.randint(150, 250)
            elif action == "defend":
                attacker["shield"] += 30
            elif action == "heal":
                attacker["hp"] = min(attacker["max_hp"], attacker["hp"] + 120)

            crit = random.random() < 0.15
            if crit and dmg:
                dmg = int(dmg * 1.5)

            if dmg:
                absorb = min(defender["shield"], dmg)
                defender["shield"] -= absorb
                dmg -= absorb
                defender["hp"] -= dmg

            next_turn = row["opponent_id"] if is_challenger else row["challenger_id"]
            winner = None
            if defender["hp"] <= 0:
                winner = uid
                next_turn = uid

            await conn.execute("""
                UPDATE battles SET state=$2::jsonb, current_turn=$3, status=$4, winner_id=$5, updated_at=NOW()
                WHERE battle_id=$1
            """, battle_id, json.dumps(state),
                 next_turn,
                 "finished" if winner else "active",
                 winner)

            await conn.execute("""
                INSERT INTO battle_logs (battle_id, turn_no, actor_id, action, payload)
                VALUES ($1, $2, $3, $4, $5::jsonb)
            """, battle_id, 1, uid, action, json.dumps({"dmg": dmg, "crit": crit}))

    if winner:
        await q.edit_message_text(
            f"🏆 *WINNER:* {uid}\nBattle `{battle_id}` finished.",
            parse_mode="Markdown",
        )
    else:
        await q.edit_message_text(
            f"⚔️ Action: *{action}*\nDmg: {dmg}{' 💥CRIT' if crit else ''}\n"
            f"Next turn: {next_turn}",
            parse_mode="Markdown",
            reply_markup=_battle_kb(battle_id),
        )