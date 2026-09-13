from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from database.db import fetch


async def cb_quests(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = update.effective_user.id
    rows = await fetch("SELECT * FROM user_quests WHERE user_id=$1", uid)
    if not rows:
        text = "*QUESTS*\n\nNo active quests. Complete battles to unlock."
    else:
        lines = ["*QUESTS*"]
        for r in rows:
            lines.append(
                "- " + r["quest_key"] + " " + str(r["progress"]) + "/" + str(r["target"])
            )
        text = "\n".join(lines)
    kb = InlineKeyboardMarkup([[InlineKeyboardButton("Home", callback_data="nav:home")]])
    await q.edit_message_text(text, parse_mode="Markdown", reply_markup=kb)