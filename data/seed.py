from database.db import execute

CHARACTERS = [
    (1, "Shadow", "Common", "Speed / stealth", 1000, 90, 40, "Shadow Step", "Shadow Veil"),
    (2, "Inferno", "Uncommon", "Fire / high damage", 1100, 120, 30, "Flame Burst", "Burning Core"),
    (3, "Frost", "Rare", "Ice / control", 1200, 110, 50, "Ice Prison", "Cold Armor"),
    (4, "Volt", "Epic", "Lightning / burst", 1300, 140, 40, "Thunder Crash", "Overcharge"),
    (5, "Void", "Legendary", "Cosmic / reality", 1500, 160, 60, "Reality Distortion", "Gravity Core"),
    (6, "Demon King", "Mythic", "End-game power", 1800, 200, 80, "King's Wrath", "Demonic Aura"),
]

WEAPONS = [
    (1, "Desert Eagle", "Common", 50, 5, 90, "High damage", 500),
    (2, "MP40", "Uncommon", 45, 8, 85, "Fast attacks", 900),
    (3, "M1887", "Rare", 80, 10, 80, "Heavy burst", 1800),
    (4, "AWM", "Epic", 120, 25, 75, "Critical damage", 3500),
    (5, "Plasma Rifle", "Legendary", 150, 15, 85, "Shield breaker", 6500),
    (6, "Rocket Launcher", "Mythic", 220, 12, 70, "Massive damage", 12000),
]

ITEMS = [
    (1, "Character Berry", "Common", "Grants Character EXP", 300),
    (2, "Weapon Core", "Common", "+100 Weapon EXP", 200),
    (3, "Advanced Core", "Rare", "+500 Weapon EXP", 900),
    (4, "Elite Core", "Epic", "+2000 Weapon EXP", 3500),
    (5, "Energy Potion", "Common", "Restores 5 Energy", 150),
]

async def seed():
    for c in CHARACTERS:
        await execute("""
            INSERT INTO characters (char_id,name,rarity,description,base_hp,base_attack,base_shield,ability,passive,enabled)
            VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,TRUE)
            ON CONFLICT (char_id) DO NOTHING
        """, *c)
    for w in WEAPONS:
        await execute("""
            INSERT INTO weapons (weapon_id,name,rarity,damage,crit,accuracy,special,price,enabled)
            VALUES ($1,$2,$3,$4,$5,$6,$7,$8,TRUE)
            ON CONFLICT (weapon_id) DO NOTHING
        """, *w)
    for i in ITEMS:
        await execute("""
            INSERT INTO items (item_id,name,rarity,description,price,enabled)
            VALUES ($1,$2,$3,$4,$5,TRUE)
            ON CONFLICT (item_id) DO NOTHING
        """, *i)