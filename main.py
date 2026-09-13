import logging
from telegram import Update
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    ContextTypes,
)
from config import BOT_TOKEN, LOG_LEVEL

from database.db import init_pool, close_pool, execute
from data.seed import seed

from handlers.start import cmd_start, cb_home
from handlers.arena import (cb_arena, cb_challenge, cmd_challenge,
                            cb_battle_accept, cb_battle_action)
from handlers.shop import cb_shop, cb_shop_weapons, cb_buy_weapon
from handlers.daily import cb_daily
from handlers.three_v_three import cb_3v3, cmd_select
from handlers.web_apps import cb_ludo, cb_uno
from handlers.admin import cmd_admin, cmd_give

logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
log = logging.getLogger("prime_x_arena")


async def post_init(app: Application):
    await init_pool()
    # Load schema if not already loaded (idempotent)
    with open("database/schema.sql", "r") as f:
        schema = f.read()
    # execute schema in one go is okay for asyncpg (multi-statement support)
    from database.db import pool
    async with pool().acquire() as conn:
        await conn.execute(schema)
    await seed()
    log.info("Database ready.")


async def post_shutdown(app: Application):
    await close_pool()


def main():
    app = (
        Application.builder()
        .token(BOT_TOKEN)
        .post_init(post_init)
        .post_shutdown(post_shutdown)
        .build()
    )

    # Commands
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("challenge", cmd_challenge))
    app.add_handler(CommandHandler("select", cmd_select))
    app.add_handler(CommandHandler("admin", cmd_admin))
    app.add_handler(CommandHandler("give", cmd_give))

    # Navigation
    app.add_handler(CallbackQueryHandler(cb_home, pattern=r"^nav:home$"))
    app.add_handler(CallbackQueryHandler(cb_arena, pattern=r"^nav:arena$|^arena:menu$"))
    app.add_handler(CallbackQueryHandler(cb_challenge, pattern=r"^arena:challenge$"))
    app.add_handler(CallbackQueryHandler(cb_shop, pattern=r"^nav:shop$"))
    app.add_handler(CallbackQueryHandler(cb_shop_weapons, pattern=r"^shop:weapons$"))
    app.add_handler(CallbackQueryHandler(cb_buy_weapon, pattern=r"^buy:weapon:\d+$"))
    app.add_handler(CallbackQueryHandler(cb_daily, pattern=r"^nav:daily$"))
    app.add_handler(CallbackQueryHandler(cb_3v3, pattern=r"^arena:3v3$"))
    app.add_handler(CallbackQueryHandler(cb_ludo, pattern=r"^nav:ludo$"))
    app.add_handler(CallbackQueryHandler(cb_uno, pattern=r"^nav:uno$"))

    # Battle
    app.add_handler(CallbackQueryHandler(cb_battle_accept, pattern=r"^battle:accept:"))
    app.add_handler(CallbackQueryHandler(cb_battle_action, pattern=r"^act:(attack|ability|defend|heal):"))

    log.info("PRIME X ARENA starting...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()