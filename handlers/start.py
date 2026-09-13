from telegram import Update
from telegram.ext import ContextTypes
from services.player import get_or_create_player, get_wallet
from utils.keyboards import home_keyboard
from config import OWNER_ID, SUPER_ADMIN_IDS

HOME_TEXT = (
    "🎮 *PRIME X ARENA*\n"
    "_FIGHT • EVOLVE • CONQUER_\n\n"
    "Welcome, challenger. Choose your path below."
)

def is_admin(uid: int) -> bool:
    return uid == OWNER_ID or uid in SUPER_ADMIN_IDS

async def cmd_start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    await get_or_create_player(user)
    wallet = await get_wallet(user.id)
    text = (
        f"{HOME_TEXT}\n\n"
        f"💰 Gold: *{wallet['gold']}*\n"
        f"💎 Gems: *{wallet['gems']}*"
    )
    await update.message.reply_text(
        text, parse_mode="Markdown",
        reply_markup=home_keyboard(is_admin(user.id)),
    )

async def cb_home(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    user = update.effective_user
    wallet = await get_wallet(user.id)
    text = (
        f"{HOME_TEXT}\n\n"
        f"💰 Gold: *{wallet['gold']}*\n"
        f"💎 Gems: *{wallet['gems']}*"
    )
    await q.edit_message_text(text, parse_mode="Markdown",
                              reply_markup=home_keyboard(is_admin(user.id)))