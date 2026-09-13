from telegram import Update
from telegram.ext import ContextTypes
from database.db import execute, fetch
from config import OWNER_ID, SUPER_ADMIN_IDS

def is_admin(uid: int) -> bool:
    return uid == OWNER_ID or uid in SUPER_ADMIN_IDS

async def cmd_admin(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if not is_admin(uid):
        return await update.message.reply_text("⛔ Access denied.")
    await execute("""
        INSERT INTO admin_logs (admin_id, action) VALUES ($1,'open_panel')
    """, uid)
    await update.message.reply_text(
        "🛡 *ADMIN PANEL*\n"
        "/give <user_id> <gold> — grant currency\n"
        "/broadcast <text> — message all users\n"
        "/stats — system stats",
        parse_mode="Markdown")

async def cmd_give(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    if len(ctx.args) != 2:
        return await update.message.reply_text("Usage: /give <user_id> <gold>")
    target, amount = int(ctx.args[0]), int(ctx.args[1])
    from services.economy import add_currency
    new_bal = await add_currency(target, "gold", amount, "admin_grant", str(update.effective_user.id))
    await execute("INSERT INTO admin_logs (admin_id,action,payload) VALUES ($1,'give',$2::jsonb)",
                  update.effective_user.id, f'{{"target":{target},"amount":{amount}}}')
    await update.message.reply_text(f"✅ {target} now has {new_bal} gold.")