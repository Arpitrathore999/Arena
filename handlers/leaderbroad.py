from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from database.db import fetch


async def cb_leaderboard(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    rows = await fetch(
        "SELECT user_id, first_name, rating, wins FROM users ORDER BY rating DESC LIMIT 10"
    )
    lines = ["*LEADERBOARD (Top 10 by Rating)*"]
    for i, r in enumerate(rows, 1):
        lines.append(
            str(i) + ". " + (r["first_name"] or str(r["user_id"]))
            + " - " + str(r["rating"]) + " (" + str(r["wins"]) + " wins)"
        )
    kb = InlineKeyboardMarkup([[InlineKeyboardButton("Home", callback_data="nav:home")]])
    await q.edit_message_text("\n".join(lines), parse_mode="Markdown", reply_markup=kb)