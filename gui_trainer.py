#!/usr/bin/env python3
"""
Shattered Pixel Dungeon GUI Trainer
Runs in background, press ` to open trainer window.
"""

import gzip
import json
import os
import sys
import threading
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox
from pynput import keyboard

SAVE_DIR = Path.home() / ".local" / "share" / ".shatteredpixel" / "shattered-pixel-dungeon"

class TrainerGUI:
    def __init__(self):
        self.scrollable_frame = None
        self.save_data = None
        self.save_path = None
        self.slot = 1
        self.root = None  # Add this to track if GUI is created
        
        # Item templates
        self.item_templates = {
            "Potion of Healing": {
                "__className": "com.shatteredpixel.shatteredpixeldungeon.items.potions.PotionOfHealing",
                "label": "crimson"
            },
            "Potion of Strength": {
                "__className": "com.shatteredpixel.shatteredpixeldungeon.items.potions.PotionOfStrength",
                "label": "pink"
            },
            "Scroll of Upgrade": {
                "__className": "com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfUpgrade",
                "label": "BERKANAN",
                "identified": True
            },
            "Scroll of Identify": {
                "__className": "com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfIdentify",
                "label": "TIWAZ",
                "identified": True
            },
            "Scroll of Magic Mapping": {
                "__className": "com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfMagicMapping",
                "label": "NAUDIZ",
                "identified": True
            },
            "Scroll of Remove Curse": {
                "__className": "com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfRemoveCurse",
                "label": "DVALIN",
                "identified": True
            },
            "Scroll of Mirror Image": {
                "__className": "com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfMirrorImage",
                "label": "LAGUZ",
                "identified": True
            },
            "Scroll of Recharging": {
                "__className": "com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfRecharging",
                "label": "OTHILA",
                "identified": True
            },
            "Scroll of Teleportation": {
                "__className": "com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfTeleportation",
                "label": "RAIDO",
                "identified": True
            },
            "Scroll of Lullaby": {
                "__className": "com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfLullaby",
                "label": "SOWILO",
                "identified": True
            },
            "Scroll of Rage": {
                "__className": "com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfRage",
                "label": "URUZ",
                "identified": True
            },
            "Scroll of Retribution": {
                "__className": "com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfRetribution",
                "label": "YNGVI",
                "identified": True
            },
            "Scroll of Terror": {
                "__className": "com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfTerror",
                "label": "ZAI",
                "identified": True
            },
            "Scroll of Transmutation": {
                "__className": "com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfTransmutation",
                "label": "ALGIZ",
                "identified": True
            },
            "Wand of Magic Missile": {
                "__className": "com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfMagicMissile",
                "curCharges": 10,
                "maxCharges": 10,
                "curChargeKnown": True,
                "partialCharge": 0,
                "resin_bonus": 0,
                "curse_infusion_bonus": False,
                "available_uses": 5,
                "uses_left_to_id": 10
            },
            "Wand of Lightning": {
                "__className": "com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfLightning",
                "curCharges": 8,
                "maxCharges": 8,
                "curChargeKnown": True,
                "partialCharge": 0,
                "resin_bonus": 0,
                "curse_infusion_bonus": False,
                "available_uses": 5,
                "uses_left_to_id": 10
            },
            "Ring of Accuracy": {
                "__className": "com.shatteredpixel.shatteredpixeldungeon.items.rings.RingOfAccuracy",
                "label": "onyx"
            },
            "Ring of Elements": {
                "__className": "com.shatteredpixel.shatteredpixeldungeon.items.rings.RingOfElements",
                "label": "ruby"
            }
        }
        
        # Food types
        self.food_templates = {
            "Food Ration": "com.shatteredpixel.shatteredpixeldungeon.items.food.Food",
            "Small Ration": "com.shatteredpixel.shatteredpixeldungeon.items.food.SmallRation",
            "Chargrilled Meat": "com.shatteredpixel.shatteredpixeldungeon.items.food.ChargrilledMeat",
            "Frozen Carpaccio": "com.shatteredpixel.shatteredpixeldungeon.items.food.FrozenCarpaccio",
            "Mystery Meat": "com.shatteredpixel.shatteredpixeldungeon.items.food.MysteryMeat",
            "Stewed Meat": "com.shatteredpixel.shatteredpixeldungeon.items.food.StewedMeat",
            "Overpriced Ration": "com.shatteredpixel.shatteredpixeldungeon.items.food.OverpricedRation",
            "Pasty": "com.shatteredpixel.shatteredpixeldungeon.items.food.Pasty"
        }
        
        self.weapon_templates = {
            "Short Sword": "com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.ShortSword",
            "Hand Axe": "com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.HandAxe",
            "Spear": "com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Spear",
            "Quarterstaff": "com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Quarterstaff",
            "Sword": "com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Sword",
            "Mace": "com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Mace"
        }
        
        self.armor_templates = {
            "Leather Armor": "com.shatteredpixel.shatteredpixeldungeon.items.armor.LeatherArmor",
            "Mail Armor": "com.shatteredpixel.shatteredpixeldungeon.items.armor.MailArmor",
            "Scale Armor": "com.shatteredpixel.shatteredpixeldungeon.items.armor.ScaleArmor",
            "Plate Armor": "com.shatteredpixel.shatteredpixeldungeon.items.armor.PlateArmor"
        }
        
        # Valid rune labels for scrolls
        self.valid_runes = {
            "BERKANAN", "TIWAZ", "NAUDIZ", "DVALIN", "LAGUZ", 
            "OTHILA", "RAIDO", "SOWILO", "URUZ", "YNGVI", "ZAI", "ALGIZ"
        }
        
        # Detected label mappings from current save
        self.detected_potion_labels = {}
        self.detected_scroll_labels = {}
        
    def detect_label_mappings(self):
        """Detect potion and scroll label mappings from identified items in inventory"""
        if not self.save_data:
            return
            
        hero = self.save_data.get('hero', {})
        inventory = hero.get('inventory', [])
        
        self.detected_potion_labels = {}
        self.detected_scroll_labels = {}
        
        for item in inventory:
            if isinstance(item, dict):
                class_name = item.get('__className', '')
                label = item.get('label', '')
                identified = item.get('identified', False)
                
                if identified and label:
                    if class_name.startswith('com.shatteredpixel.shatteredpixeldungeon.items.potions.'):
                        potion_type = class_name.split('.')[-1]
                        self.detected_potion_labels[potion_type] = label
                    elif class_name.startswith('com.shatteredpixel.shatteredpixeldungeon.items.scrolls.'):
                        scroll_type = class_name.split('.')[-1]
                        self.detected_scroll_labels[scroll_type] = label

    def load_save(self, slot):
        self.slot = slot
        save_path = SAVE_DIR / f"game{slot}" / "game.dat"
        if not save_path.exists():
            messagebox.showerror("Error", f"Save slot {slot} not found.")
            return False
        with open(save_path, 'rb') as f:
            self.save_data = json.load(gzip.GzipFile(fileobj=f))
        self.save_path = save_path
        return True

    def save_data_to_file(self):
        if self.save_data and self.save_path:
            with gzip.open(self.save_path, 'wt') as f:
                json.dump(self.save_data, f)
            messagebox.showinfo("Success", "Changes saved!")

    def clean_save(self):
        if not self.save_data:
            messagebox.showerror("Error", "No save loaded")
            return
        
        hero = self.save_data.get('hero', {})
        inventory = hero.get('inventory', [])
        cleaned_count = 0
        
        # Clean inventory
        cleaned_inventory = []
        for item in inventory:
            if isinstance(item, dict):
                class_name = item.get('__className', '')
                label = item.get('label', '')
                if class_name.startswith('com.shatteredpixel.shatteredpixeldungeon.items.scrolls.') and label not in self.valid_runes:
                    print(f"Removing invalid scroll: {class_name} with label {label}")
                    cleaned_count += 1
                    continue  # Skip invalid scroll
                elif class_name.startswith('com.shatteredpixel.shatteredpixeldungeon.items.scrolls.'):
                    print(f"Found valid scroll: {class_name} with label {label}")
            cleaned_inventory.append(item)
        
        hero['inventory'] = cleaned_inventory
        
        # Clean buffs from hero
        if 'buffs' in hero:
            original_buff_count = len(hero['buffs'])
            # Remove all buffs that might be corrupted
            hero['buffs'] = []
            cleaned_count += original_buff_count
            print(f"Removed {original_buff_count} buffs from hero")
        
        # Also clean equipment if needed
        for equip_type in ['weapon', 'armor']:
            if equip_type in hero:
                equip = hero[equip_type]
                if isinstance(equip, dict):
                    class_name = equip.get('__className', '')
                    label = equip.get('label', '')
                    if class_name.startswith('com.shatteredpixel.shatteredpixeldungeon.items.scrolls.') and label not in self.valid_runes:
                        print(f"Removing invalid equipped scroll: {class_name} with label {label}")
                        del hero[equip_type]
                        cleaned_count += 1
        
        if cleaned_count > 0:
            self.save_data_to_file()
            messagebox.showinfo("Success", f"Cleaned {cleaned_count} invalid/corrupted item(s)/buff(s) from save")
        else:
            # Check what scrolls are present
            scroll_info = []
            for item in inventory:
                if isinstance(item, dict):
                    class_name = item.get('__className', '')
                    if class_name.startswith('com.shatteredpixel.shatteredpixeldungeon.items.scrolls.'):
                        label = item.get('label', 'unknown')
                        scroll_info.append(f"{class_name.split('.')[-1]}: {label}")
            
            if scroll_info:
                info_msg = "Found scrolls:\n" + "\n".join(scroll_info)
            else:
                info_msg = "No scrolls found in inventory"
            
            messagebox.showinfo("Info", f"No invalid items found\n\n{info_msg}")

    def create_gui(self):
        self.root = tk.Tk()
        self.root.title("SPD Trainer")
        self.root.geometry("600x800")
        
        # Create scrollable frame
        self.canvas = tk.Canvas(self.root)
        self.scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = ttk.Frame(self.canvas)
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        
        # Now add all widgets to self.scrollable_frame instead of self.scrollable_frame
        
        # Save slot selection
        ttk.Label(self.scrollable_frame, text="Save Slot:").grid(row=0, column=0, padx=5, pady=5)
        self.slot_var = tk.IntVar(value=1)
        ttk.Spinbox(self.scrollable_frame, from_=1, to=10, textvariable=self.slot_var).grid(row=0, column=1, padx=5, pady=5)
        ttk.Button(self.scrollable_frame, text="Load Save", command=self.load_selected_save).grid(row=0, column=2, padx=5, pady=5)
        
        # Hero Stats
        ttk.Label(self.scrollable_frame, text="Hero Stats", font=("Arial", 12, "bold")).grid(row=1, column=0, columnspan=3, pady=10)
        
        ttk.Label(self.scrollable_frame, text="Level:").grid(row=2, column=0, sticky="e")
        self.level_var = tk.IntVar()
        ttk.Spinbox(self.scrollable_frame, from_=1, to=30, textvariable=self.level_var).grid(row=2, column=1)
        
        ttk.Label(self.scrollable_frame, text="STR:").grid(row=3, column=0, sticky="e")
        self.str_var = tk.IntVar()
        ttk.Spinbox(self.scrollable_frame, from_=1, to=30, textvariable=self.str_var).grid(row=3, column=1)
        
        ttk.Label(self.scrollable_frame, text="HP:").grid(row=4, column=0, sticky="e")
        self.hp_var = tk.IntVar()
        ttk.Spinbox(self.scrollable_frame, from_=1, to=200, textvariable=self.hp_var).grid(row=4, column=1)
        
        ttk.Label(self.scrollable_frame, text="Max HP:").grid(row=5, column=0, sticky="e")
        self.ht_var = tk.IntVar()
        ttk.Spinbox(self.scrollable_frame, from_=1, to=200, textvariable=self.ht_var).grid(row=5, column=1)
        
        self.unlimited_hp_var = tk.BooleanVar()
        ttk.Checkbutton(self.scrollable_frame, text="Unlimited HP", variable=self.unlimited_hp_var).grid(row=6, column=0, columnspan=2, pady=2)
        
        ttk.Label(self.scrollable_frame, text="Gold:").grid(row=7, column=0, sticky="e")
        self.gold_var = tk.IntVar()
        ttk.Spinbox(self.scrollable_frame, from_=0, to=100000, textvariable=self.gold_var).grid(row=7, column=1)
        
        # Weapon modifications
        ttk.Label(self.scrollable_frame, text="Weapon Modifications", font=("Arial", 12, "bold")).grid(row=7, column=0, columnspan=3, pady=10)
        
        ttk.Label(self.scrollable_frame, text="Weapon Level:").grid(row=8, column=0, sticky="e")
        self.weapon_level_var = tk.IntVar()
        ttk.Spinbox(self.scrollable_frame, from_=0, to=10, textvariable=self.weapon_level_var).grid(row=8, column=1)
        
        ttk.Label(self.scrollable_frame, text="Augment:").grid(row=9, column=0, sticky="e")
        self.augment_var = tk.StringVar(value="NONE")
        ttk.Combobox(self.scrollable_frame, textvariable=self.augment_var, values=["NONE", "SPEED", "DAMAGE", "DEFENSE"]).grid(row=9, column=1)
        
        ttk.Button(self.scrollable_frame, text="Apply Weapon Mods", command=self.apply_weapon_mods).grid(row=10, column=0, columnspan=2, pady=5)
        
        # Wand charge modification
        ttk.Label(self.scrollable_frame, text="Staff/Wand Charges", font=("Arial", 10, "bold")).grid(row=11, column=0, columnspan=3, pady=5)
        
        ttk.Label(self.scrollable_frame, text="Current Charges:").grid(row=12, column=0, sticky="e")
        self.wand_charges_var = tk.IntVar()
        ttk.Spinbox(self.scrollable_frame, from_=0, to=20, textvariable=self.wand_charges_var).grid(row=12, column=1)
        
        ttk.Label(self.scrollable_frame, text="Max Charges:").grid(row=13, column=0, sticky="e")
        self.wand_max_charges_var = tk.IntVar()
        ttk.Spinbox(self.scrollable_frame, from_=1, to=30, textvariable=self.wand_max_charges_var).grid(row=13, column=1)
        
        self.unlimited_charges_var = tk.BooleanVar()
        ttk.Checkbutton(self.scrollable_frame, text="Unlimited Charges", variable=self.unlimited_charges_var, command=self.set_wand_charges).grid(row=14, column=0, columnspan=2, pady=2)
        
        ttk.Button(self.scrollable_frame, text="Set Staff/Wand Charges", command=self.set_wand_charges).grid(row=15, column=0, columnspan=2, pady=5)
        
        # Armor modifications
        ttk.Label(self.scrollable_frame, text="Armor Modifications", font=("Arial", 12, "bold")).grid(row=15, column=0, columnspan=3, pady=10)
        
        ttk.Label(self.scrollable_frame, text="Armor Level:").grid(row=16, column=0, sticky="e")
        self.armor_level_var = tk.IntVar()
        ttk.Spinbox(self.scrollable_frame, from_=0, to=10, textvariable=self.armor_level_var).grid(row=16, column=1)
        
        ttk.Label(self.scrollable_frame, text="Augment:").grid(row=17, column=0, sticky="e")
        self.armor_augment_var = tk.StringVar(value="NONE")
        ttk.Combobox(self.scrollable_frame, textvariable=self.armor_augment_var, values=["NONE", "SPEED", "DAMAGE", "DEFENSE"]).grid(row=17, column=1)
        
        ttk.Button(self.scrollable_frame, text="Apply Armor Mods", command=self.apply_armor_mods).grid(row=18, column=0, columnspan=2, pady=5)
        
        # Add Items
        ttk.Label(self.scrollable_frame, text="Add Items", font=("Arial", 12, "bold")).grid(row=19, column=0, columnspan=3, pady=10)
        
        # Create frame for listbox and scrollbar
        listbox_frame = ttk.Frame(self.scrollable_frame)
        listbox_frame.grid(row=20, column=0, columnspan=2, padx=5, pady=5)
        
        self.item_listbox = tk.Listbox(listbox_frame, height=8)
        scrollbar = ttk.Scrollbar(listbox_frame, orient="vertical", command=self.item_listbox.yview)
        self.item_listbox.config(yscrollcommand=scrollbar.set)
        
        for item in self.item_templates.keys():
            self.item_listbox.insert(tk.END, item)
        
        self.item_listbox.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        ttk.Button(self.scrollable_frame, text="Add Selected Item", command=self.add_selected_item).grid(row=21, column=0, columnspan=2, pady=5)
        
        # Add Food
        ttk.Label(self.scrollable_frame, text="Add Food", font=("Arial", 10, "bold")).grid(row=22, column=0, columnspan=3, pady=5)
        
        self.food_var = tk.StringVar()
        ttk.Combobox(self.scrollable_frame, textvariable=self.food_var, values=list(self.food_templates.keys())).grid(row=23, column=0, columnspan=2, padx=5, pady=5)
        
        ttk.Button(self.scrollable_frame, text="Add Selected Food", command=self.add_selected_food).grid(row=24, column=0, columnspan=2, pady=5)
        
        # Replace Weapon/Armor
        ttk.Label(self.scrollable_frame, text="Replace Equipment", font=("Arial", 12, "bold")).grid(row=25, column=0, columnspan=3, pady=10)
        
        ttk.Label(self.scrollable_frame, text="New Weapon:").grid(row=26, column=0, sticky="e")
        self.new_weapon_var = tk.StringVar()
        ttk.Combobox(self.scrollable_frame, textvariable=self.new_weapon_var, values=list(self.weapon_templates.keys())).grid(row=26, column=1)
        
        ttk.Button(self.scrollable_frame, text="Replace Weapon", command=self.replace_weapon).grid(row=27, column=0, columnspan=2, pady=5)
        
        ttk.Label(self.scrollable_frame, text="New Armor:").grid(row=28, column=0, sticky="e")
        self.new_armor_var = tk.StringVar()
        ttk.Combobox(self.scrollable_frame, textvariable=self.new_armor_var, values=list(self.armor_templates.keys())).grid(row=28, column=1)
        
        ttk.Button(self.scrollable_frame, text="Replace Armor", command=self.replace_armor).grid(row=29, column=0, columnspan=2, pady=5)
        
        # Save button
        ttk.Button(self.scrollable_frame, text="Clean Save", command=self.clean_save).grid(row=31, column=0, columnspan=3, pady=5)
        ttk.Button(self.scrollable_frame, text="Save Changes", command=self.save_changes).grid(row=32, column=0, columnspan=3, pady=20)

    def load_selected_save(self):
        if self.load_save(self.slot_var.get()):
            self.detect_label_mappings()  # Detect current game's label mappings
            hero = self.save_data['hero']
            self.level_var.set(hero.get('lvl', 1))
            self.str_var.set(hero.get('STR', 10))
            self.hp_var.set(hero.get('HP', 20))
            self.ht_var.set(hero.get('HT', 20))
            # Check if unlimited HP
            if hero.get('HT', 20) >= 999999:
                self.unlimited_hp_var.set(True)
            else:
                self.unlimited_hp_var.set(False)
            self.gold_var.set(self.save_data.get('gold', 0))
            
            weapon = hero.get('weapon', {})
            self.weapon_level_var.set(weapon.get('level', 0))
            self.augment_var.set(weapon.get('augment', 'NONE'))
            
            # Set wand/staff charges if equipped
            charge_source = None
            if 'wand' in weapon:
                charge_source = weapon['wand']
            elif 'curCharges' in weapon or 'maxCharges' in weapon:
                charge_source = weapon
            
            if charge_source:
                self.wand_charges_var.set(charge_source.get('curCharges', 0))
                self.wand_max_charges_var.set(charge_source.get('maxCharges', 10))
                # Check if unlimited
                if charge_source.get('maxCharges', 10) >= 999999:
                    self.unlimited_charges_var.set(True)
                else:
                    self.unlimited_charges_var.set(False)
            else:
                self.wand_charges_var.set(0)
                self.wand_max_charges_var.set(10)
                self.unlimited_charges_var.set(False)
            
            armor = hero.get('armor', {})
            self.armor_level_var.set(armor.get('level', 0))
            self.armor_augment_var.set(armor.get('augment', 'NONE'))
            
            messagebox.showinfo("Success", f"Loaded save slot {self.slot}\n\nDetected labels:\nPotions: {len(self.detected_potion_labels)}\nScrolls: {len(self.detected_scroll_labels)}")

    def apply_weapon_mods(self):
        if not self.save_data:
            messagebox.showerror("Error", "No save loaded")
            return
        weapon = self.save_data['hero'].get('weapon', {})
        weapon['level'] = self.weapon_level_var.get()
        weapon['augment'] = self.augment_var.get()
        self.save_data_to_file()
        messagebox.showinfo("Success", "Weapon modifications applied and saved")

    def set_wand_charges(self):
        if not self.save_data:
            messagebox.showerror("Error", "No save loaded")
            return
        weapon = self.save_data['hero'].get('weapon', {})
        
        # Check if it's a wand (has 'wand' key) or staff (has charges directly)
        charge_target = None
        if 'wand' in weapon:
            charge_target = weapon['wand']
        elif 'curCharges' in weapon or 'maxCharges' in weapon:
            charge_target = weapon
        
        if charge_target:
            if self.unlimited_charges_var.get():
                charge_target['curCharges'] = 999999
                charge_target['maxCharges'] = 999999
            else:
                charge_target['curCharges'] = self.wand_charges_var.get()
                charge_target['maxCharges'] = self.wand_max_charges_var.get()
            self.save_data_to_file()
            messagebox.showinfo("Success", "Staff/Wand charges set and saved")
        else:
            messagebox.showerror("Error", "No staff/wand equipped with charges")

    def apply_armor_mods(self):
        if not self.save_data:
            messagebox.showerror("Error", "No save loaded")
            return
        armor = self.save_data['hero'].get('armor', {})
        armor['level'] = self.armor_level_var.get()
        armor['augment'] = self.armor_augment_var.get()
        self.save_data_to_file()
        messagebox.showinfo("Success", "Armor modifications applied and saved")

    def add_selected_item(self):
        if not self.save_data:
            messagebox.showerror("Error", "No save loaded")
            return
        selection = self.item_listbox.curselection()
        if not selection:
            messagebox.showerror("Error", "No item selected")
            return
        item_name = self.item_listbox.get(selection[0])
        item_template = self.item_templates[item_name].copy()
        
        # Use detected labels for current game if available
        class_name = item_template.get('__className', '')
        if class_name.startswith('com.shatteredpixel.shatteredpixeldungeon.items.potions.'):
            potion_type = class_name.split('.')[-1]
            if potion_type in self.detected_potion_labels:
                item_template['label'] = self.detected_potion_labels[potion_type]
        elif class_name.startswith('com.shatteredpixel.shatteredpixeldungeon.items.scrolls.'):
            scroll_type = class_name.split('.')[-1]
            if scroll_type in self.detected_scroll_labels:
                item_template['label'] = self.detected_scroll_labels[scroll_type]
        
        item_template.update({
            "quantity": 1,
            "level": 0,
            "cursed": False,
            "cursedKnown": False,
            "levelKnown": True,
            "kept_lost": False
        })
        self.save_data['hero']['inventory'].append(item_template)
        self.save_data_to_file()
        messagebox.showinfo("Success", f"Added {item_name} and saved")

    def add_selected_food(self):
        if not self.save_data:
            messagebox.showerror("Error", "No save loaded")
            return
        food_name = self.food_var.get()
        if not food_name:
            messagebox.showerror("Error", "No food selected")
            return
        food_class = self.food_templates[food_name]
        food_item = {
            "__className": food_class,
            "quantity": 1,
            "level": 0,
            "cursed": False,
            "cursedKnown": False,
            "levelKnown": True,
            "kept_lost": False
        }
        self.save_data['hero']['inventory'].append(food_item)
        messagebox.showinfo("Success", f"Added {food_name}")

    def replace_weapon(self):
        if not self.save_data:
            messagebox.showerror("Error", "No save loaded")
            return
        weapon_name = self.new_weapon_var.get()
        if not weapon_name:
            messagebox.showerror("Error", "No weapon selected")
            return
        weapon_class = self.weapon_templates[weapon_name]
        new_weapon = {
            "__className": weapon_class,
            "quantity": 1,
            "level": 0,
            "cursed": False,
            "cursedKnown": False,
            "levelKnown": True,
            "kept_lost": False,
            "augment": "NONE",
            "curse_infusion_bonus": False,
            "mastery_potion_bonus": False,
            "available_uses": 5,
            "uses_left_to_id": 20
        }
        self.save_data['hero']['weapon'] = new_weapon
        messagebox.showinfo("Success", f"Replaced weapon with {weapon_name}")

    def replace_armor(self):
        if not self.save_data:
            messagebox.showerror("Error", "No save loaded")
            return
        armor_name = self.new_armor_var.get()
        if not armor_name:
            messagebox.showerror("Error", "No armor selected")
            return
        armor_class = self.armor_templates[armor_name]
        new_armor = {
            "__className": armor_class,
            "quantity": 1,
            "level": 0,
            "cursed": False,
            "cursedKnown": False,
            "levelKnown": True,
            "kept_lost": False,
            "augment": "NONE",
            "curse_infusion_bonus": False,
            "glyph_hardened": False,
            "mastery_potion_bonus": False,
            "available_uses": 5,
            "uses_left_to_id": 10
        }
        self.save_data['hero']['armor'] = new_armor
        messagebox.showinfo("Success", f"Replaced armor with {armor_name}")

    def save_changes(self):
        if not self.save_data:
            messagebox.showerror("Error", "No save loaded")
            return
        hero = self.save_data['hero']
        hero['lvl'] = self.level_var.get()
        hero['STR'] = self.str_var.get()
        if self.unlimited_hp_var.get():
            hero['HP'] = 999999
            hero['HT'] = 999999
        else:
            hero['HP'] = self.hp_var.get()
            hero['HT'] = self.ht_var.get()
        self.save_data['gold'] = self.gold_var.get()
        self.save_data_to_file()

    def show_window(self):
        self.root.deiconify()  # Show the window
        self.root.lift()
        self.root.focus_force()

def on_press(key):
    try:
        if key.char == '`':
            trainer.show_window()
    except AttributeError:
        pass

if __name__ == "__main__":
    trainer = TrainerGUI()
    
    # Create GUI initially hidden
    trainer.create_gui()
    trainer.root.withdraw()
    
    # Start hotkey listener in background
    listener = keyboard.Listener(on_press=on_press)
    listener.start()
    
    print("SPD Trainer running. Press ` to open trainer window.")
    print("Close this terminal to exit the trainer.")
    
    # Start mainloop
    trainer.root.mainloop()