import random


def compute_damage(base_attack, weapon_damage, crit_chance):
    dmg = base_attack + weapon_damage + random.randint(-10, 10)
    crit = random.random() < (crit_chance / 100.0)
    if crit:
        dmg = int(dmg * 1.5)
    return max(1, dmg), crit


def apply_damage(target, dmg):
    absorb = min(target["shield"], dmg)
    target["shield"] -= absorb
    dmg -= absorb
    target["hp"] -= dmg
    return target