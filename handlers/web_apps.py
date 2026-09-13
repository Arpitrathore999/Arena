from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from telegram.ext import ContextTypes
from config import WEBAPP_URL

async def cb_ludo(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    kb = InlineKeyboardMarkup([[
        InlineKeyboardButton("🎲 Play Ludo", web_app=WebAppInfo(url=f"{WEBAPP_URL}/ludo"))
    ], [InlineKeyboardButton("🏠 Home", callback_data="nav:home")]])
    await q.edit_message_text(
        "🎲 *LUDO*\nPrivate rooms with codes. Play with friends or bots!",
        parse_mode="Markdown", reply_markup=kb)

async def cb_uno(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    kb = InlineKeyboardMarkup([[
        InlineKeyboardButton("🃏 Play UNO", web_app=WebAppInfo(url=f"{WEBAPP_URL}/uno"))
    ], [InlineKeyboardButton("🏠 Home", callback_data="nav:home")]])
    await q.edit_message_text(
        "🃏 *UNO*\nClassic card battles — server-authoritative rules.",
        parse_mode="Markdown", reply_markup=kb)