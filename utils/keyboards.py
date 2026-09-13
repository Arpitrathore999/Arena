from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from config import WEBAPP_URL

def home_keyboard(is_admin: bool = False):
    rows = [
        [InlineKeyboardButton("👤 Profile", callback_data="nav:profile"),
         InlineKeyboardButton("⚔️ Arena", callback_data="nav:arena")],
        [InlineKeyboardButton("🛒 Shop", callback_data="nav:shop"),
         InlineKeyboardButton("🎒 Inventory", callback_data="nav:inventory")],
        [InlineKeyboardButton("📜 Quests", callback_data="nav:quests"),
         InlineKeyboardButton("🏆 Leaderboard", callback_data="nav:leaderboard")],
        [InlineKeyboardButton("🎁 Daily", callback_data="nav:daily"),
         InlineKeyboardButton("🎉 Events", callback_data="nav:events")],
        [InlineKeyboardButton("🎲 Ludo", callback_data="nav:ludo"),
         InlineKeyboardButton("🃏 UNO", callback_data="nav:uno")],
    ]
    if is_admin:
        rows.append([InlineKeyboardButton("🛡️ Admin", callback_data="nav:admin")])
    return InlineKeyboardMarkup(rows)

def back_home():
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("⬅️ Back", callback_data="nav:home"),
        InlineKeyboardButton("🏠 Home", callback_data="nav:home"),
    ]])