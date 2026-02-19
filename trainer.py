#!/usr/bin/env python3
"""
Shattered Pixel Dungeon Save Trainer
Modifies hero stats and inventory in save files.
"""

import gzip
import json
import os
import sys
from pathlib import Path

SAVE_DIR = Path.home() / ".local" / "share" / ".shatteredpixel" / "shattered-pixel-dungeon"

def load_save(slot):
    save_path = SAVE_DIR / f"game{slot}" / "game.dat"
    if not save_path.exists():
        print(f"Save slot {slot} not found.")
        return None, None
    with open(save_path, 'rb') as f:
        data = json.load(gzip.GzipFile(fileobj=f))
    return data, save_path

def save_data(data, path):
    with gzip.open(path, 'wt') as f:
        json.dump(data, f)

def modify_hero(data, modifications):
    hero = data['hero']
    
    if 'level' in modifications:
        hero['lvl'] = modifications['level']
        # Adjust exp to match level (rough approximation)
        hero['exp'] = (hero['lvl'] - 1) * 5  # Simple formula
    
    if 'str' in modifications:
        hero['STR'] = modifications['str']
    
    if 'hp' in modifications:
        hero['HP'] = modifications['hp']
        hero['HT'] = max(hero['HT'], hero['HP'])  # Ensure HT >= HP
    
    if 'gold' in modifications:
        data['gold'] = modifications['gold']

def add_item_to_inventory(hero, item_class, quantity=1, level=0):
    item = {
        "__className": item_class,
        "quantity": quantity,
        "level": level,
        "cursed": False,
        "cursedKnown": False,
        "levelKnown": True,
        "kept_lost": False
    }
    # Add specific properties based on item type
    if "Potion" in item_class:
        item["label"] = "unknown"  # Will be identified in game
    elif "Scroll" in item_class:
        item["label"] = "unknown"
    elif "Ring" in item_class:
        item["label"] = "unknown"
    elif "Wand" in item_class:
        item["curCharges"] = 10
        item["maxCharges"] = 10
        item["curChargeKnown"] = True
        item["partialCharge"] = 0
        item["resin_bonus"] = 0
        item["curse_infusion_bonus"] = False
        item["available_uses"] = 5
        item["uses_left_to_id"] = 10
    elif "Weapon" in item_class or "Armor" in item_class:
        item["augment"] = "NONE"
        item["curse_infusion_bonus"] = False
        item["mastery_potion_bonus"] = False
        item["available_uses"] = 5
        item["uses_left_to_id"] = 10 if "Armor" in item_class else 20
    
    hero['inventory'].append(item)

def add_starting_gear(hero):
    # Add some useful starting items
    add_item_to_inventory(hero, "com.shatteredpixel.shatteredpixeldungeon.items.potions.PotionOfHealing", 3)
    add_item_to_inventory(hero, "com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfIdentify", 2)
    add_item_to_inventory(hero, "com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfUpgrade", 1)
    add_item_to_inventory(hero, "com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfMagicMissile", 1, 1)  # Level 1 wand

def main():
    if len(sys.argv) < 2:
        print("Usage: python trainer.py <slot> [modifications...]")
        print("Modifications: level=<num> str=<num> hp=<num> gold=<num> gear=yes")
        print("Example: python trainer.py 1 level=5 str=15 gold=100 gear=yes")
        return
    
    slot = int(sys.argv[1])
    data, path = load_save(slot)
    if data is None:
        return
    
    modifications = {}
    for arg in sys.argv[2:]:
        if '=' in arg:
            key, value = arg.split('=', 1)
            if key in ['level', 'str', 'hp', 'gold']:
                modifications[key] = int(value)
            elif key == 'gear' and value == 'yes':
                modifications['gear'] = True
    
    modify_hero(data, modifications)
    
    if 'gear' in modifications:
        add_starting_gear(data['hero'])
    
    save_data(data, path)
    print(f"Modified save slot {slot}")

if __name__ == "__main__":
    main()