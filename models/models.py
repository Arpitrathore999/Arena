class Character:
    def __init__(self, row):
        self.id = row["char_id"]
        self.name = row["name"]
        self.rarity = row["rarity"]
        self.base_hp = row["base_hp"]
        self.base_attack = row["base_attack"]
        self.base_shield = row["base_shield"]
        self.ability = row["ability"]
        self.passive = row["passive"]


class Weapon:
    def __init__(self, row):
        self.id = row["weapon_id"]
        self.name = row["name"]
        self.rarity = row["rarity"]
        self.damage = row["damage"]
        self.crit = row["crit"]
        self.accuracy = row["accuracy"]
        self.price = row["price"]