from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from database.db import fetch, pool

async def cb_shop(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("Weapons", callback_data="shop:weapons")],
        [InlineKeyboardButton("Items", callback_data="shop:items")],
        [InlineKeyboardButton("Home", callback_data="nav:home")],
    ])
    await q.edit_message_text("*SHOP*", parse_mode="Markdown", reply_markup=kb)

async def cb_shop_weapons(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    rows = await fetch("SELECT * FROM weapons WHERE enabled=TRUE ORDER BY weapon_id")
    lines = ["*WEAPON SHOP*"]
    buttons = []
    for w in rows:
        lines.append("*" + w["name"] + "* [" + w["rarity"] + "] - " +
                     str(w["price"]) + "g")
        buttons.append([InlineKeyboardButton(
            "Buy " + w["name"] + " (" + str(w["price"]) + "g)",
            callback_data="buy:weapon:" + str(w["weapon_id"]))])
    buttons.append([InlineKeyboardButton("Home", callback_data="nav:home")])
    await q.edit_message_text(
        "\n".join(lines), parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(buttons))

async def cb_buy_weapon(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    _, _, wid = q.data.split(":")
    wid = int(wid)
    uid = update.effective_user.id
    async with pool().acquire() as conn:
        async with conn.transaction():
            w = await conn.fetchrow(
                "SELECT * FROM weapons WHERE weapon_id=$1 AND enabled=TRUE", wid)
            if not w:
                return await q.answer("Unavailable", show_alert=True)
            already = await conn.fetchval(
                "SELECT 1 FROM user_weapons WHERE user_id=$1 AND weapon_id=$2",
                uid, wid)
            if already:
                return await q.answer("Already owned", show_alert=True)
            ok = await conn.fetchval(
                "UPDATE wallets SET gold = gold - $2 WHERE user_id=$1 AND gold >= $2 RETURNING gold",
                uid, w["price"])
            if ok is None:
                return await q.answer("Not enough gold", show_alert=True)
            await conn.execute(
                "INSERT INTO user_weapons (user_id, weapon_id) VALUES ($1,$2)",
                uid, wid)
            await conn.execute(
                "INSERT INTO transactions (user_id,currency,amount,reason) "
                "VALUES ($1,'gold',$2,'buy_weapon')", uid, -w["price"])
    await q.answer("Purchased!", show_alert=True)

async def cb_shop_items(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    rows = await fetch("SELECT * FROM items WHERE enabled=TRUE ORDER BY item_id")
    lines = ["*ITEM SHOP*"]
    buttons = []
    for i in rows:
        lines.append("*" + i["name"] + "* - " + str(i["price"]) + "g")
        buttons.append([InlineKeyboardButton(
            "Buy " + i["name"],
            callback_data="buy:item:" + str(i["item_id"]))])
    buttons.append([InlineKeyboardButton("Home", callback_data="nav:home")])
    await q.edit_message_text(
        "\n".join(lines), parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(buttons))

async def cb_buy_item(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    _, _, iid = q.data.split(":")
    iid = int(iid)
    uid = update.effective_user.id
    async with pool().acquire() as conn:
        async with conn.transaction():
            it = await conn.fetchrow(
                "SELECT * FROM items WHERE item_id=$1 AND enabled=TRUE", iid)
            if not it:
                return await q.answer("Unavailable", show_alert=True)
            ok = await conn.fetchval(
                "UPDATE wallets SET gold = gold - $2 WHERE user_id=$1 AND gold >= $2 RETURNING gold",
                uid, it["price"])
            if ok is None:
                return await q.answer("Not enough gold", show_alert=True)
            await conn.execute(
                "INSERT INTO inventory (user_id, item_id, quantity) VALUES ($1,$2,1) "
                "ON CONFLICT (user_id,item_id) DO UPDATE SET quantity = inventory.quantity + 1",
                uid, iid)
            await conn.execute(
                "INSERT INTO transactions (user_id,currency,amount,reason) "
                "VALUES ($1,'gold',$2,'buy_item')", uid, -it["price"])
    await q.answer("Purchased " + it["name"], show_alert=True)