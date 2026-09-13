from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from database.db import fetch


async def cb_inventory(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = update.effective_user.id

    chars = await fetch(
        "SELECT c.name, c.rarity, uc.level FROM user_characters uc "
        "JOIN characters c ON c.char_id = uc.char_id WHERE uc.user_id=$1",
        uid,
    )
    weapons = await fetch(
        "SELECT w.name, w.rarity, uw.level FROM user_weapons uw "
        "JOIN weapons w ON w.weapon_id = uw.weapon_id WHERE uw.user_id=$1",
        uid,
    )
    items = await fetch(
        "SELECT i.name, inv.quantity FROM inventory inv "
        "JOIN items i ON i.item_id = inv.item_id WHERE inv.user_id=$1",
        uid,
    )

    lines = ["*INVENTORY*", "\n*Characters:*"]
    for c in chars:
        lines.append("- " + c["name"] + " [" + c["rarity"] + "] Lv" + str(c["level"]))
    lines.append("\n*Weapons:*")
    for w in weapons:
        lines.append("- " + w["name"] + " [" + w["rarity"] + "] Lv" + str(w["level"]))
    lines.append("\n*Items:*")
    for i in items:
        lines.append("- " + i["name"] + " x" + str(i["quantity"]))

    kb = InlineKeyboardMarkup([[InlineKeyboardButton("Home", callback_data="nav:home")]])
    await q.edit_message_text("\n".join(lines), parse_mode="Markdown", reply_markup=kb)