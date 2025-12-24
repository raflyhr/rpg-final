import random
import json
import os
os.system('cls')

# ============================================================================
# GAME CONSTANTS AND CONFIGURATION
# ============================================================================

# Konstanta path untuk file save game - menyimpan progress pemain
SAVE_FILE = os.path.join(os.getcwd(), "savegame.json")


# ============================================================================
# CHARACTER CLASS DEFINITION
# ============================================================================

class CharacterClass:
    """
    Mendefinisikan template untuk setiap class karakter di game.
    Setiap class memiliki base health, base attack, dan skills unik.
    """
    def __init__(self, name, base_health, base_attack, skills=None):
        self.name = name                          # Nama class (Warrior, Mage, Archer)
        self.base_health = base_health            # Health awal untuk class ini
        self.base_attack = base_attack            # Attack awal untuk class ini
        self.skills = skills if skills is not None else []  # Skill khusus class


# ============================================================================
# GAME DATABASE: CHARACTER CLASSES
# ============================================================================

# Daftar semua class yang tersedia dengan stat awal masing-masing
CHARACTER_CLASSES = {
    "Warrior": CharacterClass("Warrior", base_health=120, base_attack=12),  # Tanky, high HP
    "Mage": CharacterClass("Mage", base_health=80, base_attack=18),         # High ATK, low HP
    "Archer": CharacterClass("Archer", base_health=100, base_attack=15),    # Balanced
}


# ============================================================================
# GAME DATABASE: SKILLS SYSTEM
# ============================================================================

# Dictionary berisi skill unik untuk setiap class
# Format: class -> list of skills dengan damage, mana cost, dan status effects
SKILLS = {
    "Warrior": [
        {"name": "Slash", "damage": 20, "mana_cost": 0, "Status_effect": None, "effect_duration": 0},
        {"name": "Shield Bash", "damage": 0, "mana_cost": 5, "Status_effect": "stunned", "effect_duration": 2}
    ],
    "Mage": [
        {"name": "Fireball", "damage": 35, "mana_cost": 15, "Status_effect": "Burned", "effect_duration": 2},
        {"name": "Ice Spike", "damage": 25, "mana_cost": 10, "Status_effect": "frozen", "effect_duration": 2}
    ],
    "Archer": [
        {"name": "Arrow Shot", "damage": 18, "mana_cost": 0, "Status_effect": None, "effect_duration": 0},
        {"name": "Multi Shot", "damage": 28, "mana_cost": 8, "Status_effect": "Bleed", "effect_duration": 2}
    ]
}


# ============================================================================
# GAME DATABASE: ITEM SOURCES
# ============================================================================

# Mendefinisikan dari mana setiap item bisa didapatkan (explore vs dungeon vs shop)
ITEM_SOURCES = {
    # Forest items - didapatkan dari explore di hutan
    "Wooden Stick": {"source": "explore", "location": "forest"},
    "Herbs": {"source": "explore", "location": "forest"},
    "Berries": {"source": "explore", "location": "forest"},
    "Mushrooms": {"source": "explore", "location": "forest"},
    "Small Stone": {"source": "explore", "location": "forest"},
    
    # Cave items - didapatkan dari explore di gua
    "Iron Ore": {"source": "explore", "location": "cave"},
    "Crystal Shard": {"source": "explore", "location": "cave"},
    "Bat Wing": {"source": "explore", "location": "cave"},
    "Cave Mushroom": {"source": "explore", "location": "cave"},
    "Small Gemstone": {"source": "explore", "location": "cave"},
    
    # Mountain items - didapatkan dari explore di gunung
    "Eagle Feather": {"source": "explore", "location": "mountain"},
    "Goat Horn": {"source": "explore", "location": "mountain"},
    "Yeti Fur": {"source": "explore", "location": "mountain"},
    "Mountain Flower": {"source": "explore", "location": "mountain"},
    "Small Gold Nugget": {"source": "explore", "location": "mountain"},
    
    # Dungeon items - drop dari monster di dungeon
    "Monster Fang": {"source": "dungeon", "monster": "Orc"},
    "Dragon Scale": {"source": "dungeon", "monster": "Dragon"},
    "Demon Horn": {"source": "dungeon", "monster": "Demon"},
    "Ancient Rune": {"source": "dungeon", "monster": "Ancient Spirit"},
    "Vampire Fang": {"source": "dungeon", "monster": "Vampire"},
    
    # Shop items - dibeli dari toko, tidak bisa di-farm
    "Sword": {"source": "shop", "price": 50},
    "Bow": {"source": "shop", "price": 45},
    "Shield": {"source": "shop", "price": 30},
    "Armor": {"source": "shop", "price": 60},
}


# ============================================================================
# GAME DATABASE: CRAFTING RECIPES
# ============================================================================

# Sistem crafting - pemain bisa membuat item baru dari materials
# Format: output_item -> {ingredients (dict), description, output_type}
CRAFTING_RECIPES = {
    "Wooden Sword": {
        "ingredients": {"Wooden Stick": 1, "Small Stone": 2},
        "description": "A basic sword made from wood and stone",
        "output_type": "equipment"
    },
    "Iron Sword": {
        "ingredients": {"Iron Ore": 3, "Small Stone": 1},
        "description": "A strong iron sword",
        "output_type": "equipment"
    },
    "Magic Bow": {
        "ingredients": {"Eagle Feather": 5, "Crystal Shard": 2, "Mountain Flower": 3},
        "description": "A bow infused with magic",
        "output_type": "equipment"
    },
    "Dragon Armor": {
        "ingredients": {"Dragon Scale": 5, "Iron Ore": 4, "Demon Horn": 1},
        "description": "Legendary armor crafted from dragon scales",
        "output_type": "equipment"
    },
    "Health Elixir": {
        "ingredients": {"Berries": 3, "Mushrooms": 2, "Herbs": 2},
        "description": "Restores 100 health",
        "output_type": "potion"
    },
    "Mana Stone": {
        "ingredients": {"Crystal Shard": 3, "Small Gemstone": 2, "Mountain Flower": 1},
        "description": "Restores 50 mana",
        "output_type": "potion"
    },
    "Super Potion": {
        "ingredients": {"Berries": 5, "Herbs": 3, "Mushrooms": 4},
        "description": "A powerful healing potion restoring 150 health",
        "output_type": "potion"
    }
}


# ============================================================================
# MAIN PLAYER CLASS
# ============================================================================

class Player:
    """
    Kelas utama yang merepresentasikan pemain dalam game.
    Menghandle semua stats pemain, inventory, equipment, dan method-method aksi.
    """
    
    def __init__(self, name, health=100, klass=None, attack=10, xp=0, level=1, floor=1,
                 inventory=None, potions=None, gold=0, skills=None, mana=50, 
                 max_health=None, max_mana=None, mana_regen=5):
        # Identitas pemain
        self.name = name                                      # Nama karakter
        self.klass = klass                                    # Class: Warrior/Mage/Archer
        
        # Health & Mana management
        self.max_health = max_health if max_health is not None else health
        self.health = min(self.max_health, health)            # Current HP
        self.max_mana = max_mana if max_mana is not None else mana
        self.mana = min(self.max_mana, mana)                  # Current Mana
        self.mana_regen = mana_regen                          # Mana yang restore per turn
        
        # Battle stats
        self.attack = attack                                  # Damage output
        self.level = level                                    # Tingkat level pemain
        self.xp = xp                                          # Experience points
        self.floor = floor                                    # Dungeon floor saat ini
        
        # Inventory dan equipment
        self.inventory = inventory if inventory is not None else []  # Items yang bisa dipakai/dijual
        self.potions = potions if potions is not None else {}       # Potion inventory
        self.materials = {}                                   # Bahan crafting
        self.equipment = {                                    # Slot equipment pemain
            "weapon": None,
            "offhand": None,
            "armor": None,
            "helmet": None,
            "boots": None,
            "ring": None,
            "accessory": None
        }
        
        # Currency dan Skills
        self.gold = gold                                      # Uang pemain
        self.skills = skills if skills is not None else (SKILLS.get(klass, []) if 'SKILLS' in globals() else [])

    # ========================================================================
    # SAVE/LOAD METHODS
    # ========================================================================

    def to_dict(self):
        """Convert player data to dictionary untuk disave ke JSON file."""
        return {
            "name": self.name,
            "klass": self.klass,
            "health": self.health,
            "max_health": self.max_health,
            "mana": self.mana,
            "max_mana": self.max_mana,
            "attack": self.attack,
            "xp": self.xp,
            "level": self.level,
            "floor": self.floor,
            "inventory": self.inventory,
            "potions": self.potions,
            "materials": self.materials,
            "gold": self.gold,
            "skills": self.skills,
            "equipment": self.equipment,
        }

    @classmethod
    def from_dict(cls, data):
        """Recreate Player object dari data yang di-load dari save file."""
        player = cls(
            name=data.get("name", "Unknown"),
            klass=data.get("klass"),
            health=data.get("health", 100),
            attack=data.get("attack", 10),
            xp=data.get("xp", 0),
            level=data.get("level", 1),
            floor=data.get("floor", 1),
            inventory=data.get("inventory", []),
            potions=data.get("potions", {}),
            gold=data.get("gold", 0),
            skills=data.get("skills", []),
            mana=data.get("mana", 50),
            max_health=data.get("max_health", 100),
            max_mana=data.get("max_mana", 50)
        )
        player.materials = data.get("materials", {})
        equipment = data.get("equipment")
        if isinstance(equipment, dict):
            default_slots = {
                "weapon": None,
                "offhand": None,
                "armor": None,
                "helmet": None,
                "boots": None,
                "ring": None,
                "accessory": None
            }
            default_slots.update(equipment)
            player.equipment = default_slots
        
        return player

    # ========================================================================
    # BATTLE METHODS
    # ========================================================================

    def take_damage(self, damage):
        """Mengurangi health pemain sebesar damage amount."""
        self.health -= damage

    def is_alive(self):
        """Mengecek apakah pemain masih hidup (health > 0)."""
        return self.health > 0

    # ========================================================================
    # PROGRESSION METHODS
    # ========================================================================

    def earn_xp(self, amount):
        """Menambah XP pemain (bisa trigger level up)."""
        self.xp += amount

    def level_up(self):
        """
        Meningkatkan level pemain.
        Menaikkan max health, max mana, attack, dan me-reset XP.
        """
        self.level += 1
        self.max_health += 10
        self.max_mana += 5
        self.attack += 5
        self.xp = 0
        self.health = self.max_health
        self.mana = self.max_mana

    def get_xp_for_next_level(self):
        """Mengembalikan XP yang dibutuhkan untuk level berikutnya."""
        return max(1, 100 * self.level)

    # ========================================================================
    # HEALING & MANA RESTORATION
    # ========================================================================

    def heal(self, amount):
        """Heal pemain tapi tidak melebihi max_health. Return amount yang di-heal."""
        if amount <= 0:
            return 0
        prev = self.health
        self.health = min(self.max_health, self.health + amount)
        return self.health - prev

    def restore_mana(self, amount):
        """Restore mana tapi tidak melebihi max_mana. Return amount yang di-restore."""
        if amount <= 0:
            return 0
        prev = self.mana
        self.mana = min(self.max_mana, self.mana + amount)
        return self.mana - prev

    # ========================================================================
    # EQUIPMENT STAT MANAGEMENT
    # ========================================================================

    def apply_item_stats(self, item_info):
        """Apply stat bonus dari item ketika di-equip."""
        if not item_info:
            return
        self.attack += item_info.get("attack", 0)
        hp = item_info.get("health", 0)
        self.max_health += hp
        self.health = min(self.max_health, self.health + hp)

    def remove_item_stats(self, item_info):
        """Remove stat bonus dari item ketika di-unequip."""
        if not item_info:
            return
        self.attack -= item_info.get("attack", 0)
        hp = item_info.get("health", 0)
        self.max_health = max(1, self.max_health - hp)
        self.health = min(self.health, self.max_health)

    # ========================================================================
    # SHOPPING METHODS
    # ========================================================================

    def buy_item(self, item_name, shop):
        """Buy item dari shop - tambah ke inventory tanpa apply stats."""
        if item_name in shop.items:
            item = shop.items[item_name]
            price = item["price"]
            if self.gold >= price:
                self.gold -= price
                print(f"You bought a {item_name} for {price} gold.")
                self.inventory.append(item_name)
                print(f"Added {item_name} to your inventory.")
                auto_save(self)
                return True
            else:
                print("You don't have enough gold to buy this item.")
                return False
        else:
            print("Item not available in the shop.")
            return False

    def buy_potion(self, potion_name, shop):
        """Buy potion dari shop."""
        if potion_name in shop.potions:
            potion = shop.potions[potion_name]
            price = potion["price"]
            if self.gold >= price:
                self.gold -= price
                print(f"You bought a {potion_name} for {price} gold.")
                self.potions[potion_name] = self.potions.get(potion_name, 0) + 1
                auto_save(self)
            else:
                print("You don't have enough gold to buy this potion.")
        else:
            print("Potion not available in the shop.")

    # ========================================================================
    # EQUIPMENT METHODS
    # ========================================================================

    def can_equip(self, item_name, shop):
        """
        Cek apakah pemain bisa equip item berdasarkan class restrictions.
        Return (boolean, error_message).
        """
        info = shop.items.get(item_name)
        if not info:
            return False, "Item not found."
        
        allowed = info.get("allowed_classes")
        if allowed is None:
            return True, ""  # None = semua class bisa equip
        
        if self.klass not in allowed:
            return False, f"Only {', '.join(allowed)} can equip {item_name}."
        
        return True, ""

    def equip(self, item_name, shop):
        """
        Equip item dari inventory - APPLY stats pada saat ini.
        Automatically unequip item lama di slot yang sama.
        """
        if item_name not in self.inventory:
            print("You don't have that item.")
            return False
        
        # Cek class restrictions
        can_equip, error_msg = self.can_equip(item_name, shop)
        if not can_equip:
            print(f"Cannot equip: {error_msg}")
            return False
        
        info = shop.items.get(item_name)
        if not info or "type" not in info:
            print("Item cannot be equipped.")
            return False
        
        # Map item type ke equipment slot
        type_to_slot = {
            "sword": "weapon",
            "bow": "weapon",
            "staff": "weapon",
            "shield": "offhand",
            "armor": "armor",
            "helmet": "helmet",
            "boots": "boots",
            "ring": "ring",
            "bracelet": "accessory",
        }
        slot = type_to_slot.get(info["type"].lower())
        if not slot:
            print("Unknown item type.")
            return False
        
        # Unequip item lama di slot ini jika ada
        if self.equipment.get(slot):
            self.unequip(slot, shop)
        
        # Equip item baru dan apply stats
        self.inventory.remove(item_name)
        self.equipment[slot] = item_name
        self.apply_item_stats(info)
        print(f"Equipped {item_name} to {slot}.")
        auto_save(self)
        return True

    def unequip(self, slot, shop):
        """Unequip item dari slot - REMOVE stats."""
        if slot not in self.equipment:
            print("Invalid slot.")
            return False
        item_name = self.equipment.get(slot)
        if not item_name:
            print("Nothing to unequip.")
            return False
        info = shop.items.get(item_name, {})
        self.remove_item_stats(info)
        self.inventory.append(item_name)
        self.equipment[slot] = None
        print(f"Unequipped {item_name} from {slot}.")
        auto_save(self)
        return True

    # ========================================================================
    # UI/DISPLAY METHODS
    # ========================================================================

    def show_materials(self):
        """Display crafting materials inventory."""
        print("\n=== Crafting Materials ===")
        if not self.materials:
            print("You have no materials.")
        else:
            for idx, (material, qty) in enumerate(sorted(self.materials.items()), 1):
                source_info = ITEM_SOURCES.get(material, {})
                source = source_info.get("source", "unknown")
                print(f"{idx}. {material} (x{qty}) - Source: {source}")

    def show_stats(self):
        """Display semua stats pemain."""
        os.system('cls')
        print("=== Player Stats ===")
        print(f"Name        : {self.name}")
        print(f"Class       : {self.klass}")
        print(f"Level       : {self.level}")
        print(f"XP          : {self.xp}/{self.get_xp_for_next_level()}")
        print(f"Health      : {self.health}/{self.max_health}")
        print(f"Mana        : {self.mana}/{self.max_mana}")
        print(f"Attack      : {self.attack}")
        print(f"Gold        : {self.gold}")
        print(f"Floor       : {self.floor}")
        print("\nEquipped:")
        for slot, item in self.equipment.items():
            print(f"- {slot.capitalize()}: {item if item else 'Empty'}")

    def show_inventory(self, shop=None):
        """Display inventory, potions, dan equipped items."""
        print("\n=== Inventory ===")
        consumables = []
        equipables = []
        if shop:
            for item in self.inventory:
                info = shop.items.get(item, {})
                typ = info.get("type", "consumable")
                if typ != "consumable":
                    equipables.append(item)
                else:
                    consumables.append(item)
        else:
            consumables = list(self.inventory)

        if consumables:
            print("Items:")
            for idx, item in enumerate(consumables, 1):
                print(f"{idx}. {item}")
        else:
            print("No items in inventory.")

        if equipables:
            print("\nEquipable items:")
            for idx, item in enumerate(equipables, 1):
                print(f"{idx}. {item}")

        if self.potions:
            print("\nPotions:")
            for potion, qty in self.potions.items():
                print(f"- {potion}: {qty}")
        else:
            print("\nNo potions in inventory.")

        print("\nEquipped:")
        for slot, item in self.equipment.items():
            print(f"- {slot.capitalize()}: {item if item else 'Empty'}")

    def manage_equipment(self, shop):
        """Interactive menu untuk equip/unequip items."""
        while True:
            os.system('cls')
            print("=== Equipment Manager ===")
            print("Equipped:")
            for slot, item in self.equipment.items():
                print(f"- {slot.capitalize()}: {item if item else 'Empty'}")
            print("\nInventory (equipable items marked):")
            equippable = []
            for idx, item in enumerate(self.inventory, 1):
                info = shop.items.get(item, {})
                typ = info.get("type", "consumable")
                mark = f"[{typ}]" if typ != "consumable" else ""
                print(f"{idx}. {item} {mark}")
                if typ != "consumable":
                    equippable.append((idx, item))
            print("\nCommands:")
            print("E <number> - Equip item by inventory number")
            print("U <slot>   - Unequip slot name (weapon/offhand/armor/helmet/boots/ring/accessory)")
            print("B - Back")
            cmd = input("Enter command: ").strip().lower()
            if cmd == 'b':
                break
            if cmd.startswith('e '):
                parts = cmd.split()
                if len(parts) == 2 and parts[1].isdigit():
                    idx = int(parts[1]) - 1
                    if 0 <= idx < len(self.inventory):
                        self.equip(self.inventory[idx], shop)
                    else:
                        print("Invalid inventory number.")
                else:
                    print("Invalid command format.")
                input("Press Enter to continue...")
            elif cmd.startswith('u '):
                parts = cmd.split()
                if len(parts) == 2:
                    slot = parts[1]
                    if slot in self.equipment:
                        self.unequip(slot, shop)
                    else:
                        print("Invalid slot name.")
                else:
                    print("Invalid command format.")
                input("Press Enter to continue...")
            else:
                print("Unknown command.")
                input("Press Enter to continue...")
    
    def to_dict(self):
        """Convert player data to a dictionary for saving."""
        return {
            "name": self.name,
            "klass": self.klass,
            "health": self.health,
            "max_health": self.max_health,
            "mana": self.mana,
            "max_mana": self.max_mana,
            "attack": self.attack,
            "xp": self.xp,
            "level": self.level,
            "floor": self.floor,
            "inventory": self.inventory,
            "potions": self.potions,
            "materials": self.materials,  # ADD THIS
            "gold": self.gold,
            "skills": self.skills,
            "equipment": self.equipment,
        }

    @classmethod
    def from_dict(cls, data):
        """Recreate a Player object from saved data."""
        player = cls(
            name=data.get("name", "Unknown"),
            klass=data.get("klass"),
            health=data.get("health", 100),
            attack=data.get("attack", 10),
            xp=data.get("xp", 0),
            level=data.get("level", 1),
            floor=data.get("floor", 1),
            inventory=data.get("inventory", []),
            potions=data.get("potions", {}),
            gold=data.get("gold", 0),
            skills=data.get("skills", []),
            mana=data.get("mana", 50),
            max_health=data.get("max_health", 100),
            max_mana=data.get("max_mana", 50)
        )
        # restore materials
        player.materials = data.get("materials", {})
        
        # restore equipment if present in save
        equipment = data.get("equipment")
        if isinstance(equipment, dict):
            default_slots = {
                "weapon": None,
                "offhand": None,
                "armor": None,
                "helmet": None,
                "boots": None,
                "ring": None,
                "accessory": None
            }
            default_slots.update(equipment)
            player.equipment = default_slots
        
        return player
    
    def show_materials(self):
        """Display crafting materials inventory."""
        print("\n=== Crafting Materials ===")
        if not self.materials:
            print("You have no materials.")
        else:
            for idx, (material, qty) in enumerate(sorted(self.materials.items()), 1):
                source_info = ITEM_SOURCES.get(material, {})
                source = source_info.get("source", "unknown")
                print(f"{idx}. {material} (x{qty}) - Source: {source}")

class Monster:
    def __init__(self, name, health, attack, xpmin, xpmax, goldmin, goldmax, status_effect=None, effect_duration=0):
        self.name = name
        self.health = health
        self.attack = attack
        self.xpmin = xpmin
        self.xpmax = xpmax
        self.goldmin = goldmin
        self.goldmax = goldmax
        self.status_effect = status_effect
        self.effect_duration = effect_duration  # durasi status effect

    def take_damage(self, damage):
        """Mengurangi health monster."""
        self.health -= damage

    def is_alive(self):
        """Cek apakah monster masih hidup."""
        return self.health > 0
    
def forest_monsters():
    """Return random forest monster dari database."""
    monsters = get_monsters_by_location("forest")
    if not monsters:
        return [create_monster_from_db("Goblin")]
    monster_name = random.choice(monsters)
    return [create_monster_from_db(monster_name)]
    
def cave_monsters():
    """Return random cave monster dari database."""
    monsters = get_monsters_by_location("cave")
    if not monsters:
        return [create_monster_from_db("Stone Golem")]
    monster_name = random.choice(monsters)
    return [create_monster_from_db(monster_name)]

def mountain_monsters():
    """Return random mountain monster dari database."""
    monsters = get_monsters_by_location("mountain")
    if not monsters:
        return [create_monster_from_db("Eagle")]
    monster_name = random.choice(monsters)
    return [create_monster_from_db(monster_name)]

def get_low_tier_monsters():
    """Get low tier monsters untuk dungeon floor 1-5."""
    monsters = get_monsters_by_tier("low")
    if not monsters:
        return [create_monster_from_db("Goblin")]
    return [create_monster_from_db(name) for name in monsters]

def get_mid_tier_monsters():
    """Get mid tier monsters untuk dungeon floor 6-10."""
    monsters = get_monsters_by_tier("mid")
    if not monsters:
        return [create_monster_from_db("Orc")]
    return [create_monster_from_db(name) for name in monsters]

def get_high_tier_monsters():
    """Get high tier monsters untuk dungeon floor 11-15."""
    monsters = get_monsters_by_tier("high")
    if not monsters:
        return [create_monster_from_db("Troll")]
    return [create_monster_from_db(name) for name in monsters]

def get_boss_tier_monsters():
    """Get boss tier monsters untuk dungeon floor 16+."""
    monsters = get_monsters_by_tier("boss")
    if not monsters:
        return [create_monster_from_db("Dragon")]
    return [create_monster_from_db(name) for name in monsters]

def get_monster_for_floor(floor):
    """Get random monster untuk floor tertentu."""
    if floor <= 5:
        monsters = get_low_tier_monsters()
    elif floor <= 10:
        monsters = get_mid_tier_monsters()
    elif floor <= 15:
        monsters = get_high_tier_monsters()
    else:
        monsters = get_boss_tier_monsters()
    return random.choice(monsters) if monsters else create_monster_from_db("Goblin")

def forestfate():
    outcomes = ["You found something!", "You found a small treasure!", "A wild monster appear!", "You fell into a trap and lost some health."]
    return random.choice(outcomes)

def get_forest_loot():
    return [
        "Wooden Stick",
        "Herbs",
        "Berries",
        "Mushrooms",
        "Small Stone"
    ]
    
def cavefate():
    outcomes = ["You found something!", "You found a small treasure!", "A wild monster appear!", "You fell into a trap and lost some health."]
    return random.choice(outcomes)

def get_cave_loot():
    return [
        "Iron Ore",
        "Crystal Shard",
        "Bat Wing",
        "Cave Mushroom",
        "Small Gemstone"
    ]
    
def mountainfate():
    outcomes = ["You found something!", "You found a small treasure!", "A wild monster appear!", "You fell into a trap and lost some health."]
    return random.choice(outcomes)

def get_mountain_loot():
    return [
        "Eagle Feather",
        "Goat Horn",
        "Yeti Fur",
        "Mountain Flower",
        "Small Gold Nugget"
    ]

class Shop:
    """
    Kelas yang merepresentasikan toko di town.
    Menjual equipment dan potions kepada pemain.
    """
    def __init__(self):
        # Dictionary dari semua item yang bisa dibeli
        # Format: item_name -> {price, health_bonus, attack_bonus, type, allowed_classes}
        self.items = {
            # Weapons (weapon slot)
            "Sword": {"price": 50, "health": 0, "attack": 15, "type": "sword", "allowed_classes": ["Warrior", "Paladin"]},
            "Bow": {"price": 45, "health": 0, "attack": 18, "type": "bow", "allowed_classes": ["Archer"]},
            "Wooden Stick": {"price": 15, "health": 0, "attack": 8, "type": "sword", "allowed_classes": None},
            "Iron Axe": {"price": 70, "health": 0, "attack": 20, "type": "sword", "allowed_classes": ["Warrior"]},
            "Magic Staff": {"price": 85, "health": 5, "attack": 22, "type": "staff", "allowed_classes": ["Mage"]},
            
            # Off-hand (offhand slot)
            "Shield": {"price": 30, "health": 20, "attack": 0, "type": "shield", "allowed_classes": ["Warrior"]},
            "Wooden Shield": {"price": 20, "health": 10, "attack": 0, "type": "shield", "allowed_classes": None},
            "Iron Shield": {"price": 60, "health": 40, "attack": 5, "type": "shield", "allowed_classes": ["Warrior"]},
            
            # Armor (armor slot)
            "Armor": {"price": 60, "health": 40, "attack": 0, "type": "armor", "allowed_classes": None},
            "Iron Armor": {"price": 80, "health": 60, "attack": 5, "type": "armor", "allowed_classes": ["Warrior"]},
            "Leather Armor": {"price": 45, "health": 30, "attack": 2, "type": "armor", "allowed_classes": ["Archer"]},
            "Mithril Armor": {"price": 150, "health": 100, "attack": 10, "type": "armor", "allowed_classes": None},
            "Mage Robe": {"price": 70, "health": 25, "attack": 8, "type": "armor", "allowed_classes": ["Mage"]},
            
            # Helmet (helmet slot)
            "Iron Helmet": {"price": 35, "health": 15, "attack": 0, "type": "helmet", "allowed_classes": ["Warrior"]},
            "Wooden Helm": {"price": 20, "health": 8, "attack": 0, "type": "helmet", "allowed_classes": None},
            "Golden Crown": {"price": 100, "health": 25, "attack": 5, "type": "helmet", "allowed_classes": ["Mage"]},
            "Ranger Hood": {"price": 40, "health": 12, "attack": 3, "type": "helmet", "allowed_classes": ["Archer"]},
            
            # Boots (boots slot)
            "Boots": {"price": 25, "health": 0, "attack": 5, "type": "boots", "allowed_classes": None},
            "Iron Boots": {"price": 40, "health": 10, "attack": 8, "type": "boots", "allowed_classes": ["Warrior"]},
            "Leather Boots": {"price": 20, "health": 5, "attack": 3, "type": "boots", "allowed_classes": ["Archer"]},
            "Speed Boots": {"price": 60, "health": 0, "attack": 12, "type": "boots", "allowed_classes": ["Archer", "Mage"]},
            
            # Ring (ring slot)
            "Magic Ring": {"price": 80, "health": 10, "attack": 10, "type": "ring", "allowed_classes": ["Mage"]},
            "Protection Ring": {"price": 70, "health": 20, "attack": 0, "type": "ring", "allowed_classes": None},
            "Strength Ring": {"price": 75, "health": 0, "attack": 15, "type": "ring", "allowed_classes": ["Warrior"]},
            "Wisdom Ring": {"price": 65, "health": 15, "attack": 8, "type": "ring", "allowed_classes": ["Mage"]},
            
            # Bracelet/Accessory (accessory slot)
            "Bracelet": {"price": 40, "health": 8, "attack": 5, "type": "bracelet", "allowed_classes": None},
            "Iron Bracelet": {"price": 55, "health": 12, "attack": 8, "type": "bracelet", "allowed_classes": ["Warrior"]},
            "Mana Bracelet": {"price": 90, "health": 0, "attack": 0, "type": "bracelet", "allowed_classes": ["Mage"]},
            "Power Bracelet": {"price": 85, "health": 5, "attack": 20, "type": "bracelet", "allowed_classes": ["Warrior"]},
            "Agility Bracelet": {"price": 75, "health": 0, "attack": 18, "type": "bracelet", "allowed_classes": ["Archer"]},
        }
        
        # Dictionary dari semua potion yang bisa dibeli
        # Format: potion_name -> {price, heal_amount, mana_restore, description}
        self.potions = {
            "Berries": {"price": 5, "heal": 10, "mana": 0, "desc": "Restore 10 health."},
            "Herbs": {"price": 8, "heal": 15, "mana": 0, "desc": "Restore 15 health."},
            "Mushrooms": {"price": 12, "heal": 20, "mana": 0, "desc": "Restore 20 health."},
            "Small Health Potion": {"price": 10, "heal": 20, "mana": 0, "desc": "Restore 20 health."},
            "Medium Health Potion": {"price": 25, "heal": 50, "mana": 0, "desc": "Restore 50 health."},
            "Large Health Potion": {"price": 50, "heal": 100, "mana": 0, "desc": "Restore 100 health."},
            "Mana Potion": {"price": 30, "heal": 0, "mana": 30, "desc": "Restore 30 mana."},
            "Full Restore": {"price": 100, "heal": 100, "mana": 50, "desc": "Restore 100 health and 50 mana."}
        }

    def display_items(self):
        print("Welcome to the Shop! Items available for purchase:")
        print("\n=== Weapons ===")
        weapons = {k:v for k,v in self.items.items() if v['type'] in ('sword', 'bow', 'staff') and k not in EXPLORE_ONLY_ITEMS}
        for idx, (item, info) in enumerate(sorted(weapons.items()), 1):
            class_txt = f" [For: {', '.join(info['allowed_classes'])}]" if info.get('allowed_classes') else " [For: All]"
            print(f"{idx}. {item} - {info['price']} gold | +{info['attack']} ATK, +{info['health']} HP{class_txt}")
        
        print("\n=== Off-hand ===")
        offhand = {k:v for k,v in self.items.items() if v['type'] == 'shield' and k not in EXPLORE_ONLY_ITEMS}
        for idx, (item, info) in enumerate(sorted(offhand.items()), 1):
            class_txt = f" [For: {', '.join(info['allowed_classes'])}]" if info.get('allowed_classes') else " [For: All]"
            print(f"{idx}. {item} - {info['price']} gold | +{info['attack']} ATK, +{info['health']} HP{class_txt}")
        
        print("\n=== Armor ===")
        armor = {k:v for k,v in self.items.items() if v['type'] == 'armor' and k not in EXPLORE_ONLY_ITEMS}
        for idx, (item, info) in enumerate(sorted(armor.items()), 1):
            class_txt = f" [For: {', '.join(info['allowed_classes'])}]" if info.get('allowed_classes') else " [For: All]"
            print(f"{idx}. {item} - {info['price']} gold | +{info['attack']} ATK, +{info['health']} HP{class_txt}")
        
        print("\n=== Helmet ===")
        helmet = {k:v for k,v in self.items.items() if v['type'] == 'helmet' and k not in EXPLORE_ONLY_ITEMS}
        for idx, (item, info) in enumerate(sorted(helmet.items()), 1):
            class_txt = f" [For: {', '.join(info['allowed_classes'])}]" if info.get('allowed_classes') else " [For: All]"
            print(f"{idx}. {item} - {info['price']} gold | +{info['attack']} ATK, +{info['health']} HP{class_txt}")
        
        print("\n=== Boots ===")
        boots = {k:v for k,v in self.items.items() if v['type'] == 'boots' and k not in EXPLORE_ONLY_ITEMS}
        for idx, (item, info) in enumerate(sorted(boots.items()), 1):
            class_txt = f" [For: {', '.join(info['allowed_classes'])}]" if info.get('allowed_classes') else " [For: All]"
            print(f"{idx}. {item} - {info['price']} gold | +{info['attack']} ATK, +{info['health']} HP{class_txt}")
        
        print("\n=== Ring ===")
        rings = {k:v for k,v in self.items.items() if v['type'] == 'ring' and k not in EXPLORE_ONLY_ITEMS}
        for idx, (item, info) in enumerate(sorted(rings.items()), 1):
            class_txt = f" [For: {', '.join(info['allowed_classes'])}]" if info.get('allowed_classes') else " [For: All]"
            print(f"{idx}. {item} - {info['price']} gold | +{info['attack']} ATK, +{info['health']} HP{class_txt}")
        
        print("\n=== Bracelet ===")
        bracelet = {k:v for k,v in self.items.items() if v['type'] == 'bracelet' and k not in EXPLORE_ONLY_ITEMS}
        for idx, (item, info) in enumerate(sorted(bracelet.items()), 1):
            class_txt = f" [For: {', '.join(info['allowed_classes'])}]" if info.get('allowed_classes') else " [For: All]"
            print(f"{idx}. {item} - {info['price']} gold | +{info['attack']} ATK, +{info['health']} HP{class_txt}")
        
        return [item for item, _ in sorted(self.items.items()) if item not in EXPLORE_ONLY_ITEMS]

    def display_potions(self):
        print("Potions available for purchase:")
        sorted_potions = sorted(self.potions.items())
        for idx, (potion, info) in enumerate(sorted_potions, 1):
            effect = []
            if info.get("heal", 0) > 0:
                effect.append(f"Heals {info['heal']} HP")
            if info.get("mana", 0) > 0:
                effect.append(f"Restores {info['mana']} Mana")
            print(f"{idx}. {potion} - {info['price']} gold | {', '.join(effect)} | {info['desc']}")
        return [potion for potion, _ in sorted_potions]

    def buy_item(self, player, item_name):
        """DEPRECATED - gunakan player.buy_item() instead"""
        if item_name in self.items:
            item = self.items[item_name]
            price = item["price"]
            if player.gold >= price:
                player.gold -= price
                print(f"You bought a {item_name} for {price} gold.")
                player.inventory.append(item_name)
                print(f"Added {item_name} to your inventory.")
                auto_save(player)
                return True
            else:
                print("You don't have enough gold to buy this item.")
                return False
        else:
            print("Item not available in the shop.")
            return False

    def buy_potion(self, player, potion_name):
        if potion_name in self.potions:
            potion = self.potions[potion_name]
            price = potion["price"]
            if player.gold >= price:
                player.gold -= price
                print(f"You bought a {potion_name} for {price} gold.")
                player.potions[potion_name] = player.potions.get(potion_name, 0) + 1
                auto_save(player)  # AUTOSAVE
            else:
                print("You don't have enough gold to buy this potion.")
        else:
            print("Potion not available in the shop.")

# NEW: map foraged items -> potion key dan qty
FORAGED_TO_POTION = {
    "Berries": ("Berries", 1),
    "Herbs": ("Herbs", 1),
    "Mushrooms": ("Mushrooms", 1),
    "Cave Mushroom": ("Mushrooms", 1),
    "Forest Mushroom": ("Mushrooms", 1),
}

# HAPUS Wooden Stick dari sini — dia adalah material craft saja
FORAGED_TO_EQUIPMENT = {
    "Eagle Feather": ("Bow", 1),
    "Goat Horn": ("Magic Staff", 1),
}

# NEW: Item explore TIDAK bisa dibeli, hanya dari explore
# Mereka bisa jadi materials + equipment + potion sekaligus
EXPLORE_ONLY_ITEMS = {
    # Forest items
    "Wooden Stick": {
        "can_be_material": True,
        "can_be_equipment": False,  # material craft hanya
        "can_be_potion": False,
        "type": None
    },
    "Herbs": {
        "can_be_material": True,
        "can_be_equipment": False,
        "can_be_potion": True,  # jadi potion juga
        "type": None
    },
    "Berries": {
        "can_be_material": True,
        "can_be_equipment": False,
        "can_be_potion": True,
        "type": None
    },
    "Mushrooms": {
        "can_be_material": True,
        "can_be_equipment": False,
        "can_be_potion": True,
        "type": None
    },
    "Small Stone": {
        "can_be_material": True,
        "can_be_equipment": False,
        "can_be_potion": False,
        "type": None
    },
    
    # Cave items
    "Iron Ore": {
        "can_be_material": True,
        "can_be_equipment": False,
        "can_be_potion": False,
        "type": None
    },
    "Crystal Shard": {
        "can_be_material": True,
        "can_be_equipment": False,
        "can_be_potion": False,
        "type": None
    },
    "Bat Wing": {
        "can_be_material": True,
        "can_be_equipment": False,
        "can_be_potion": False,
        "type": None
    },
    "Cave Mushroom": {
        "can_be_material": True,
        "can_be_equipment": False,
        "can_be_potion": True,
        "type": None
    },
    "Small Gemstone": {
        "can_be_material": True,
        "can_be_equipment": False,
        "can_be_potion": False,
        "type": None
    },
    
    # Mountain items
    "Eagle Feather": {
        "can_be_material": True,
        "can_be_equipment": True,
        "can_be_potion": False,
        "type": None
    },
    "Goat Horn": {
        "can_be_material": True,
        "can_be_equipment": True,
        "can_be_potion": False,
        "type": None
    },
    "Yeti Fur": {
        "can_be_material": True,
        "can_be_equipment": False,
        "can_be_potion": False,
        "type": None
    },
    "Mountain Flower": {
        "can_be_material": True,
        "can_be_equipment": False,
        "can_be_potion": False,
        "type": None
    },
    "Small Gold Nugget": {
        "can_be_material": True,
        "can_be_equipment": False,
        "can_be_potion": False,
        "type": None
    },
    
    # Dungeon items
    "Monster Fang": {
        "can_be_material": True,
        "can_be_equipment": False,
        "can_be_potion": False,
        "type": None
    },
    "Dragon Scale": {
        "can_be_material": True,
        "can_be_equipment": False,
        "can_be_potion": False,
        "type": None
    },
    "Demon Horn": {
        "can_be_material": True,
        "can_be_equipment": False,
        "can_be_potion": False,
        "type": None
    },
    "Ancient Rune": {
        "can_be_material": True,
        "can_be_equipment": False,
        "can_be_potion": False,
        "type": None
    },
    "Vampire Fang": {
        "can_be_material": True,
        "can_be_equipment": False,
        "can_be_potion": False,
        "type": None
    },
}

def add_loot_or_potion(player, loot):
    """Jika loot ada di FORAGED_TO_POTION, konversi menjadi potion,
       kalau tidak masukkan ke inventory biasa."""
    mapping = FORAGED_TO_POTION.get(loot)
    if mapping:
        potion_name, qty = mapping
        player.potions[potion_name] = player.potions.get(potion_name, 0) + qty
        print(f"You foraged {loot} and gained {qty}x {potion_name}.")
    else:
        player.inventory.append(loot)
        print(f"You found {loot}. It was added to your inventory.")
    auto_save(player)  # ensure consistent autosave after foraging

def add_loot_or_equipment(player, loot):
    """Jika loot ada di FORAGED_TO_EQUIPMENT, konversi menjadi equipment,
       kalau tidak masukkan ke inventory biasa."""
    mapping = FORAGED_TO_EQUIPMENT.get(loot)
    if mapping:
        equipment_name, qty = mapping
        for _ in range(qty):
            player.inventory.append(equipment_name)
        print(f"You foraged {loot} and gained {qty}x {equipment_name}.")
    else:
        player.inventory.append(loot)
        print(f"You found {loot}. It was added to your inventory.")
    auto_save(player)

def add_dungeon_loot(player, loot):
    """Tambahkan loot dari dungeon ke materials."""
    if loot in ITEM_SOURCES and ITEM_SOURCES[loot].get("source") == "dungeon":
        player.materials[loot] = player.materials.get(loot, 0) + 1
        print(f"You obtained {loot} from the monster!")
    else:
        player.materials[loot] = player.materials.get(loot, 0) + 1
        print(f"You obtained {loot}!")
    auto_save(player)

def revive_player(player):
    print("\nYou have been revived, but you lost some items, potions, gold, and a level as a penalty!")

    # Hilangkan hingga 3 item random dari inventory
    lost_items = []
    if player.inventory:
        remove_count = min(3, len(player.inventory))
        for _ in range(remove_count):
            lost = random.choice(player.inventory)
            player.inventory.remove(lost)
            lost_items.append(lost)
    if lost_items:
        print(f"You lost these items: {', '.join(lost_items)}")

    # Hilangkan hingga 3 potion random (jumlah dikurangi 1 per potion)
    lost_potions = []
    potion_keys = list(player.potions.keys())
    if potion_keys:
        remove_count = min(3, len(potion_keys))
        for potion in random.sample(potion_keys, remove_count):
            if player.potions[potion] > 0:
                player.potions[potion] -= 1
                lost_potions.append(potion)
                if player.potions[potion] == 0:
                    del player.potions[potion]
    if lost_potions:
        print(f"You lost one of each of these potions: {', '.join(lost_potions)}")

    # Hilangkan gold maksimal 30%
    if player.gold is not None and player.gold > 0:
        gold_lost = int(player.gold * random.uniform(0.15, 0.3))
        player.gold -= gold_lost
        print(f"You lost {gold_lost} gold.")

    # Level turun 1, minimal 1
    if player.level > 1:
        player.level -= 1
        # kurangi max health saat level turun (jika diinginkan) atau biarkan tetap
        player.max_health = max(1, player.max_health - 10)
        print(f"Your level decreased to {player.level}.")
    else:
        print("Your level is already at the minimum (1).")

    # Revive: restore to max_health and max_mana
    player.health = player.max_health
    player.mana = player.max_mana
    print(f"You are revived with {player.health}/{player.max_health} health and {player.mana}/{player.max_mana} mana!\n")
    auto_save(player)

def battle(player, monster):
    battle_result = None  # Track hasil battle: 'won', 'lost', 'fled'
    
    while player.is_alive() and monster.is_alive():
        os.system('cls')
        print(f"{player.name}'s health: {player.health} | Mana: {player.mana}")
        print("============ VS ============")
        print(f"{monster.name}'s health: {monster.health}")
        print("\nWhat will you do?")
        print("1. Attack")
        print("2. Skill")
        print("3. Potion")
        print("4. Run")
        choice = input("Enter your choice: ")

        if choice == '1':
            # Player attacks the monster
            critical_hit = random.random() < 0.25
            if critical_hit:
                damage = random.randint(0, player.attack) * 2
                if damage == 0:
                    print("You tried to attack but missed!")
                else:
                    print("Critical Hit!")
                    print(f"You attack the {monster.name} for {damage} damage!")
                    monster.take_damage(damage)
            else:
                damage = random.randint(0, player.attack)
                if damage == 0:
                    print("You tried to attack but missed!")
                else:
                    print(f"You attack the {monster.name} for {damage} damage!")
                    monster.take_damage(damage)
            player.mana = min(player.max_mana, player.mana + player.mana_regen)

            # Apply damage-over-time effects first (Burned / Bleed)
            if monster.status_effect in ("Burned", "Bleed"):
                dot_damage = random.randint(1, 10)
                print(f"The {monster.name} is {monster.status_effect} and takes {dot_damage} damage over time!")
                monster.take_damage(dot_damage)
                monster.effect_duration -= 1
                if monster.effect_duration <= 0:
                    monster.status_effect = None
                    monster.effect_duration = 0

            # If monster is stunned/frozen it cannot attack this turn
            if monster.status_effect in ("stunned", "frozen"):
                print(f"The {monster.name} is {monster.status_effect} and cannot attack!")
                monster.effect_duration -= 1
                if monster.effect_duration <= 0:
                    monster.status_effect = None
                    monster.effect_duration = 0
            else:
                # Monster attacks as usual
                critical_hit = random.random() < 0.25
                if critical_hit:
                    damage = random.randint(0, monster.attack) * 2
                    if damage == 0:
                        print(f"The {monster.name} tried to attack but missed!")
                    else:
                        print("Monster Critical Hit!")
                        print(f"The {monster.name} attacks you for {damage} damage!")
                        player.take_damage(damage)
                else:
                    damage = random.randint(0, monster.attack)
                    if damage == 0:
                        print(f"The {monster.name} tried to attack but missed!")
                    else:
                        print(f"The {monster.name} attacks you for {damage} damage!")
                        player.take_damage(damage)
            input("Press Enter to continue...")
        elif choice == '2':
            if not player.skills:
                print("You have no skills available.")
                input("Press Enter to continue...")
                continue
            print("Available skills:")
            for idx, skill in enumerate(player.skills, 1):
                status_txt = f", Status Effect: {skill.get('Status_effect', '')} ({skill.get('effect_duration', 0)} turn)" if skill.get('Status_effect') else ""
                print(f"{idx}. {skill['name']} (Damage: {skill['damage']}, Mana Cost: {skill['mana_cost']}{status_txt})")
            skill_choice = input("Choose a skill by number: ")
            if skill_choice.isdigit() and 1 <= int(skill_choice) <= len(player.skills):
                skill = player.skills[int(skill_choice)-1]
                if player.mana < skill["mana_cost"]:
                    print("Not enough mana!")
                    input("Press Enter to continue...")
                    continue
                player.mana -= skill["mana_cost"]
                number = random.randint(0, 10)
                if number < 5:
                    print(f"You used {skill['name']} and hit the {monster.name} for {skill['damage']} damage!")
                    monster.take_damage(skill["damage"])
                    # Terapkan status effect jika ada
                    if skill.get('Status_effect'):
                        monster.status_effect = skill['Status_effect']
                        monster.effect_duration = skill.get('effect_duration', 1)
                        print(f"{monster.name} is now affected by {skill['Status_effect']} for {monster.effect_duration} turn(s)!")
                else:
                    print(f"You used {skill['name']} but missed!")

                # Monster attacks the player
                if monster.status_effect in ("stunned", "frozen"):
                    print(f"The {monster.name} is {monster.status_effect} and cannot attack!")
                    monster.effect_duration -= 1
                    if monster.effect_duration <= 0:
                        monster.status_effect = None
                        monster.effect_duration = 0
                elif monster.status_effect in ("Burned", "Bleed"):
                    print(f"The {monster.name} is {monster.status_effect} and got damaged over time!")
                    monster.effect_duration -= 1
                    monster.health -= random.randint(1, 10)
                    if monster.effect_duration <= 0:
                        monster.status_effect = None
                        monster.effect_duration = 0
                else:
                    critical_hit = random.random() < 0.25
                    if critical_hit:
                        damage = random.randint(0, monster.attack) * 2
                        print("Monster Critical Hit!")
                    else:
                        damage = random.randint(0, monster.attack)
                    print(f"The {monster.name} attacks you for {damage} damage!")
                    player.take_damage(damage)
                input("Press Enter to continue...")
            else:
                print("Invalid skill choice.")
                input("Press Enter to continue...")
        elif choice == '3':
            if not player.potions:
                print("You have no potions!")
                input("Press Enter to continue...")
                continue
            print("Available potions:")
            for idx, (potion, qty) in enumerate(player.potions.items(), 1):
                effect = []
                pinfo = Shop().potions.get(potion, {})
                if pinfo.get("heal", 0) > 0:
                    effect.append(f"Heal {pinfo['heal']}")
                if pinfo.get("mana", 0) > 0:
                    effect.append(f"Mana +{pinfo['mana']}")
                print(f"{idx}. {potion} (Qty: {qty}) - {' & '.join(effect)}")
            potion_choice = input("Choose a potion by number: ")
            if potion_choice.isdigit() and 1 <= int(potion_choice) <= len(player.potions):
                potion_name = list(player.potions.keys())[int(potion_choice)-1]
                if player.potions[potion_name] > 0:
                    pinfo = Shop().potions[potion_name]
                    if pinfo.get("heal", 0) > 0:
                        healed = player.heal(pinfo['heal'])
                        print(f"You healed {healed} health! ({player.health}/{player.max_health})")
                    if pinfo.get("mana", 0) > 0:
                        restored = player.restore_mana(pinfo['mana'])
                        print(f"You restored {restored} mana! ({player.mana}/{player.max_mana})")
                    player.potions[potion_name] -= 1
                    if player.potions[potion_name] == 0:
                        del player.potions[potion_name]
                    auto_save(player)  # AUTOSAVE
                else:
                    print("You don't have that potion.")
            input("Press Enter to continue...")
        elif choice == '4':
            print("You run away from the battle. Coward!")
            if random.random() < 0.5:
                print("You successfully fled the battle!")
                battle_result = 'fled'  # Set hasil battle
                break
            else:
                print("Failed to flee! The monster attacks you as you try to escape!")
                damage = random.randint(0, monster.attack)
                print(f"The {monster.name} attacks you for {damage} damage!")
                player.take_damage(damage)
            input("Press Enter to continue...")
        else:
            print("Invalid choice. Try again.")
            input("Press Enter to continue...")

    # Cek hasil battle SETELAH loop selesai
    if battle_result == 'fled':
        print("You managed to escape!")
        return
    elif player.is_alive() and not monster.is_alive():
        xp_earned = random.randint(monster.xpmin, monster.xpmax)
        gold_earned = random.randint(monster.goldmin, monster.goldmax)
        player.gold += gold_earned
        player.earn_xp(xp_earned)
        player.floor += 1
        
        # NEW: Drop loot dari monster
        possible_drops = ["Monster Fang", "Dragon Scale", "Demon Horn", "Ancient Rune", "Vampire Fang"]
        if random.random() < 0.6:  # 60% chance drop
            dropped_loot = random.choice(possible_drops)
            add_dungeon_loot(player, dropped_loot)
        
        print(f"You defeated the {monster.name} and earned {xp_earned} XP and {gold_earned} Gold!")
        auto_save(player)  # save after victory
        input("Press Enter to continue...")
    elif not player.is_alive():
        print("You were defeated by the monster!")
        input("Press Enter to continue...")
        revive_player(player)

def save_game(player, filename=SAVE_FILE):
    try:
        tmp = filename + ".tmp"
        with open(tmp, "w") as f:
            json.dump(player.to_dict(), f, indent=2)
        os.replace(tmp, filename)  # atomic replace
        print("Game saved!")
    except Exception as e:
        print(f"Failed to save game: {e}")

def load_game(filename=SAVE_FILE):
    # If no file, or file empty, return None to start a new game
    if not os.path.exists(filename):
        return None
    try:
        if os.path.getsize(filename) == 0:
            print("Save file is empty. Starting new game.")
            return None
    except OSError:
        pass

    try:
        with open(filename, "r") as f:
            data = json.load(f)
        return Player.from_dict(data)
    except (json.JSONDecodeError, ValueError):
        print("Save file is corrupted or contains invalid JSON. Starting new game.")
        return None
    except Exception as e:
        print(f"Failed to load save: {e}")
        return None

def auto_save(player, filename=SAVE_FILE):
    """Silent autosave tanpa print message; atomic write."""
    try:
        tmp = filename + ".tmp"
        with open(tmp, "w") as f:
            json.dump(player.to_dict(), f, indent=2)
        os.replace(tmp, filename)
    except Exception as e:
        # tetap tampilkan error agar developer tahu ada masalah penyimpanan
        print(f"Autosave failed: {e}")

def add_loot_to_inventory(player, loot):
    """Tambahkan loot ke inventory/materials sesuai tipenya.
    Prioritas: craft materials > potion > equipment > inventory umum"""
    
    # Priority 1: Cek apakah ini bahan craft (di CRAFTING_RECIPES)
    is_craft_material = any(
        loot in recipe["ingredients"] 
        for recipe in CRAFTING_RECIPES.values()
    )
    if is_craft_material:
        player.materials[loot] = player.materials.get(loot, 0) + 1
        print(f"You found {loot}. It was added to your crafting materials.")
        auto_save(player)
        return
    
    # Priority 2: Cek apakah ini potion
    mapping = FORAGED_TO_POTION.get(loot)
    if mapping:
        potion_name, qty = mapping
        player.potions[potion_name] = player.potions.get(potion_name, 0) + qty
        print(f"You foraged {loot} and gained {qty}x {potion_name}.")
        auto_save(player)
        return
    
    # Priority 3: Cek apakah ini equipment
    mapping = FORAGED_TO_EQUIPMENT.get(loot)
    if mapping:
        equipment_name, qty = mapping
        for _ in range(qty):
            player.inventory.append(equipment_name)
        print(f"You foraged {loot} and gained {qty}x {equipment_name}!")
        auto_save(player)
        return
    
    # Fallback: masuk ke materials (default untuk explore items)
    player.materials[loot] = player.materials.get(loot, 0) + 1
    print(f"You found {loot}. It was added to your crafting materials.")
    auto_save(player)

def add_dungeon_loot(player, loot):
    """Tambahkan loot dari dungeon ke materials."""
    if loot in ITEM_SOURCES and ITEM_SOURCES[loot].get("source") == "dungeon":
        player.materials[loot] = player.materials.get(loot, 0) + 1
        print(f"You obtained {loot} from the monster!")
    else:
        player.materials[loot] = player.materials.get(loot, 0) + 1
        print(f"You obtained {loot}!")
    auto_save(player)

def show_crafting_menu(player):
    """Interactive crafting menu."""
    while True:
        os.system('cls')
        print("=== Crafting Menu ===")
        print("1. View Recipes")
        print("2. View Materials")
        print("3. Craft Item")
        print("4. Back")
        choice = input("Enter your choice: ")
        
        if choice == '1':
            os.system('cls')
            print("=== Available Recipes ===\n")
            for idx, (craft_name, recipe) in enumerate(sorted(CRAFTING_RECIPES.items()), 1):
                print(f"{idx}. {craft_name} ({recipe['output_type']})")
                print(f"   Description: {recipe['description']}")
                print(f"   Ingredients:")
                for ingredient, qty in recipe['ingredients'].items():
                    print(f"   - {ingredient}: {qty}")
                print()
            input("Press Enter to continue...")
            
        elif choice == '2':
            player.show_materials()
            input("Press Enter to continue...")
            
        elif choice == '3':
            os.system('cls')
            print("=== Craft Item ===\n")
            recipe_list = sorted(CRAFTING_RECIPES.items())
            for idx, (craft_name, _) in enumerate(recipe_list, 1):
                print(f"{idx}. {craft_name}")
            
            craft_choice = input("Choose recipe by number (or 'b' to go back): ")
            if craft_choice.lower() == 'b':
                continue
            
            if craft_choice.isdigit() and 1 <= int(craft_choice) <= len(recipe_list):
                craft_name, recipe = recipe_list[int(craft_choice)-1]
                ingredients = recipe['ingredients']
                
                # Check apakah player punya semua material
                can_craft = True
                missing = []
                for ingredient, qty in ingredients.items():
                    have = player.materials.get(ingredient, 0)
                    if have < qty:
                        can_craft = False
                        missing.append(f"{ingredient} (have {have}, need {qty})")
                
                if not can_craft:
                    print(f"\nCannot craft {craft_name}!")
                    print("Missing materials:")
                    for m in missing:
                        print(f"- {m}")
                else:
                    # Consume materials
                    for ingredient, qty in ingredients.items():
                        player.materials[ingredient] -= qty
                        if player.materials[ingredient] == 0:
                            del player.materials[ingredient]
                    
                    # Add crafted item
                    if recipe['output_type'] == 'equipment':
                        player.inventory.append(craft_name)
                        print(f"\n✓ Successfully crafted {craft_name}!")
                        print(f"  Added to your inventory.")
                    elif recipe['output_type'] == 'potion':
                        player.potions[craft_name] = player.potions.get(craft_name, 0) + 1
                        print(f"\n✓ Successfully crafted {craft_name}!")
                        print(f"  Added to your potions.")
                    
                    auto_save(player)
                
                input("Press Enter to continue...")
            else:
                print("Invalid choice.")
                input("Press Enter to continue...")
                
        elif choice == '4':
            break
        else:
            print("Invalid choice.")
            input("Press Enter to continue...")
            
# NEW: Centralized Monster Registry
MONSTER_DATABASE = {
    # Forest Monsters
    "Goblin": {
        "health": 50, "attack": 8, "xpmin": 10, "xpmax": 20,
        "goldmin": 5, "goldmax": 15,
        "locations": ["forest"],
        "tier": "low",
        "drops": {
            "Monster Fang": 0.4,
            "Small Stone": 0.3,
            "Berries": 0.2
        }
    },
    "Treant": {
        "health": 40, "attack": 6, "xpmin": 8, "xpmax": 18,
        "goldmin": 3, "goldmax": 10,
        "locations": ["forest"],
        "tier": "low",
        "drops": {
            "Wooden Stick": 0.5,
            "Herbs": 0.4
        }
    },
    "Orc": {
        "health": 70, "attack": 15, "xpmin": 15, "xpmax": 30,
        "goldmin": 10, "goldmax": 20,
        "locations": ["forest", "mountain"],
        "tier": "mid",
        "drops": {
            "Monster Fang": 0.6,
            "Iron Ore": 0.3
        }
    },
    "Bandit": {
        "health": 50, "attack": 16, "xpmin": 16, "xpmax": 24,
        "goldmin": 5, "goldmax": 12,
        "locations": ["forest"],
        "tier": "mid",
        "drops": {
            "Small Gold Nugget": 0.5,
            "Monster Fang": 0.3
        }
    },
    "Golem": {
        "health": 120, "attack": 18, "xpmin": 28, "xpmax": 45,
        "goldmin": 25, "goldmax": 35,
        "locations": ["forest", "mountain", "cave"],
        "tier": "high",
        "drops": {
            "Iron Ore": 0.6,
            "Crystal Shard": 0.4
        }
    },
    
    # Cave Monsters
    "Stone Golem": {
        "health": 35, "attack": 7, "xpmin": 7, "xpmax": 15,
        "goldmin": 4, "goldmax": 12,
        "locations": ["cave"],
        "tier": "low",
        "drops": {
            "Small Stone": 0.6,
            "Iron Ore": 0.3
        }
    },
    "Spider": {
        "health": 45, "attack": 9, "xpmin": 9, "xpmax": 17,
        "goldmin": 6, "goldmax": 14,
        "locations": ["cave", "forest"],
        "tier": "low",
        "drops": {
            "Bat Wing": 0.5,
            "Monster Fang": 0.3
        }
    },
    "Zombie": {
        "health": 65, "attack": 12, "xpmin": 14, "xpmax": 28,
        "goldmin": 8, "goldmax": 18,
        "locations": ["cave"],
        "tier": "mid",
        "drops": {
            "Monster Fang": 0.7,
            "Small Gemstone": 0.3
        }
    },
    "Skeleton": {
        "health": 60, "attack": 13, "xpmin": 13, "xpmax": 25,
        "goldmin": 7, "goldmax": 15,
        "locations": ["cave"],
        "tier": "mid",
        "drops": {
            "Small Stone": 0.5,
            "Crystal Shard": 0.4
        }
    },
    "Giant Rat": {
        "health": 55, "attack": 10, "xpmin": 11, "xpmax": 22,
        "goldmin": 5, "goldmax": 10,
        "locations": ["cave"],
        "tier": "mid",
        "drops": {
            "Bat Wing": 0.6,
            "Small Gemstone": 0.2
        }
    },
    
    # Mountain Monsters
    "Eagle": {
        "health": 40, "attack": 10, "xpmin": 12, "xpmax": 20,
        "goldmin": 8, "goldmax": 15,
        "locations": ["mountain"],
        "tier": "low",
        "drops": {
            "Eagle Feather": 0.8,
            "Small Gold Nugget": 0.3
        }
    },
    "Mountain Goat": {
        "health": 60, "attack": 14, "xpmin": 16, "xpmax": 30,
        "goldmin": 10, "goldmax": 20,
        "locations": ["mountain"],
        "tier": "mid",
        "drops": {
            "Goat Horn": 0.7,
            "Mountain Flower": 0.5
        }
    },
    "Yeti": {
        "health": 90, "attack": 20, "xpmin": 25, "xpmax": 40,
        "goldmin": 20, "goldmax": 30,
        "locations": ["mountain"],
        "tier": "high",
        "drops": {
            "Yeti Fur": 0.6,
            "Ice Shard": 0.4
        }
    },
    "Harpy": {
        "health": 70, "attack": 18, "xpmin": 20, "xpmax": 35,
        "goldmin": 15, "goldmax": 25,
        "locations": ["mountain"],
        "tier": "high",
        "drops": {
            "Eagle Feather": 0.5,
            "Crystal Shard": 0.4
        }
    },
    "Wyvern": {
        "health": 110, "attack": 22, "xpmin": 30, "xpmax": 50,
        "goldmin": 25, "goldmax": 35,
        "locations": ["mountain"],
        "tier": "high",
        "drops": {
            "Dragon Scale": 0.6,
            "Crystal Shard": 0.5
        }
    },
    
    # Dungeon Monsters
    "Bat": {
        "health": 35, "attack": 7, "xpmin": 7, "xpmax": 15,
        "goldmin": 4, "goldmax": 12,
        "locations": ["dungeon"],
        "tier": "low",
        "drops": {
            "Bat Wing": 0.7,
            "Small Gemstone": 0.2
        }
    },
    "Rat": {
        "health": 30, "attack": 5, "xpmin": 5, "xpmax": 12,
        "goldmin": 2, "goldmax": 8,
        "locations": ["dungeon"],
        "tier": "low",
        "drops": {
            "Small Stone": 0.4,
            "Berries": 0.2
        }
    },
    "Wolf": {
        "health": 55, "attack": 14, "xpmin": 12, "xpmax": 22,
        "goldmin": 6, "goldmax": 13,
        "locations": ["dungeon"],
        "tier": "mid",
        "drops": {
            "Monster Fang": 0.6,
            "Yeti Fur": 0.2
        }
    },
    "Slime": {
        "health": 40, "attack": 6, "xpmin": 8, "xpmax": 18,
        "goldmin": 3, "goldmax": 10,
        "locations": ["dungeon"],
        "tier": "low",
        "drops": {
            "Crystal Shard": 0.5,
            "Small Gemstone": 0.3
        }
    },
    "Troll": {
        "health": 100, "attack": 20, "xpmin": 25, "xpmax": 40,
        "goldmin": 20, "goldmax": 30,
        "locations": ["dungeon"],
        "tier": "high",
        "drops": {
            "Monster Fang": 0.7,
            "Iron Ore": 0.4
        }
    },
    "Vampire": {
        "health": 90, "attack": 22, "xpmin": 22, "xpmax": 38,
        "goldmin": 15, "goldmax": 25,
        "locations": ["dungeon"],
        "tier": "high",
        "drops": {
            "Vampire Fang": 0.8,
            "Crystal Shard": 0.3
        }
    },
    "Witch": {
        "health": 80, "attack": 25, "xpmin": 20, "xpmax": 35,
        "goldmin": 10, "goldmax": 20,
        "locations": ["dungeon"],
        "tier": "high",
        "drops": {
            "Ancient Rune": 0.6,
            "Crystal Shard": 0.5
        }
    },
    "Lizardman": {
        "health": 85, "attack": 19, "xpmin": 21, "xpmax": 33,
        "goldmin": 12, "goldmax": 22,
        "locations": ["dungeon"],
        "tier": "high",
        "drops": {
            "Dragon Scale": 0.5,
            "Monster Fang": 0.4
        }
    },
    "Hydra": {
        "health": 220, "attack": 30, "xpmin": 55, "xpmax": 110,
        "goldmin": 60, "goldmax": 120,
        "locations": ["dungeon"],
        "tier": "boss",
        "drops": {
            "Dragon Scale": 0.8,
            "Demon Horn": 0.6,
            "Ancient Rune": 0.4
        }
    },
    "Dragon": {
        "health": 200, "attack": 35, "xpmin": 50, "xpmax": 100,
        "goldmin": 50, "goldmax": 100,
        "locations": ["dungeon"],
        "tier": "boss",
        "drops": {
            "Dragon Scale": 0.9,
            "Crystal Shard": 0.7,
            "Treasure": 0.5
        }
    },
    "Demon": {
        "health": 180, "attack": 32, "xpmin": 45, "xpmax": 90,
        "goldmin": 40, "goldmax": 80,
        "locations": ["dungeon"],
        "tier": "boss",
        "drops": {
            "Demon Horn": 0.8,
            "Ancient Rune": 0.6,
            "Monster Fang": 0.5
        }
    },
    "Dark Knight": {
        "health": 160, "attack": 28, "xpmin": 40, "xpmax": 80,
        "goldmin": 30, "goldmax": 70,
        "locations": ["dungeon"],
        "tier": "boss",
        "drops": {
            "Iron Ore": 0.6,
            "Ancient Rune": 0.5,
            "Crystal Shard": 0.4
        }
    },
    "Ancient Spirit": {
        "health": 150, "attack": 40, "xpmin": 60, "xpmax": 120,
        "goldmin": 70, "goldmax": 130,
        "locations": ["dungeon"],
        "tier": "boss",
        "drops": {
            "Ancient Rune": 0.9,
            "Vampire Fang": 0.6,
            "Treasure": 0.7
        }
    },
}

def create_monster_from_db(monster_name):
    """Create Monster instance dari MONSTER_DATABASE."""
    if monster_name not in MONSTER_DATABASE:
        return None
    
    data = MONSTER_DATABASE[monster_name]
    monster = Monster(
        name=monster_name,
        health=data["health"],
        attack=data["attack"],
        xpmin=data["xpmin"],
        xpmax=data["xpmax"],
        goldmin=data["goldmin"],
        goldmax=data["goldmax"]
    )
    return monster

def get_random_loot(monster_name):
    """Get random loot dari monster berdasarkan drop table."""
    if monster_name not in MONSTER_DATABASE:
        return None
    
    drops = MONSTER_DATABASE[monster_name]["drops"]
    for item, chance in drops.items():
        if random.random() < chance:
            return item
    return None

def get_monsters_by_tier(tier):
    """Get semua monster names dengan tier tertentu (low, mid, high, boss)."""
    return [name for name, data in MONSTER_DATABASE.items() if data["tier"] == tier]

def get_monsters_by_location(location):
    """Get semua monster names yang bisa spawn di location tertentu."""
    return [name for name, data in MONSTER_DATABASE.items() if location in data["locations"]]

if __name__ == "__main__":
    player = load_game()
    if not player:
        player_name = input("Enter your character's name: ")
        print("Choose your class:")
        for idx, cname in enumerate(CHARACTER_CLASSES.keys(), 1):
            print(f"{idx}. {cname}")
        while True:
            class_choice = input("Enter class number: ")
            if class_choice.isdigit() and 1 <= int(class_choice) <= len(CHARACTER_CLASSES):
                class_name = list(CHARACTER_CLASSES.keys())[int(class_choice) - 1]
                char_class = CHARACTER_CLASSES[class_name]
                break
            else:
                print("Invalid choice. Try again.")
        player = Player(
            name=player_name,
            klass=char_class.name,
            health=char_class.base_health,
            attack=char_class.base_attack
        )
    shop = Shop()
    
    while True:
        os.system('cls')
        print("=== Main Menu ===")
        print("1. Explore")
        print("2. Dungeon Challenge")
        print("3. Town")
        print("4. Inventory")
        print("5. Stats")
        print("6. Save Game")
        print("7. Load Game")
        print("8. Crafting")
        print("9. Equipment")
        print("q. Quit")
        main_choice = input("Enter your choice: ")

        if main_choice == '1':
            while True:
                os.system('cls')
                print("=== Explore Menu ===")
                print("1. Forest")
                print("2. Cave")
                print("3. Mountain")
                print("q. Back to Main Menu")
                explore_choice = input("Enter your choice: ")

                if explore_choice == '1':
                    while True:
                        outcome = forestfate()
                        os.system('cls')
                        print(outcome)
                        if outcome == "You found something!":
                            loot = random.choice(get_forest_loot())
                            add_loot_or_potion(player, loot)
                            auto_save(player)  # AUTOSAVE
                            
                        elif outcome == "You found a small treasure!":
                            gold_found = random.randint(5, 20)
                            print(f"You found {gold_found} gold!")
                            player.gold += gold_found
                            auto_save(player)  # AUTOSAVE
                            
                        elif outcome == "A wild monster appear!":
                            monster = random.choice(forest_monsters())
                            print(f"A wild {monster.name} appears!\n")
                            battle(player, monster)
                            auto_save(player)  # AUTOSAVE setelah battle selesai
                            
                        elif outcome == "You fell into a trap and lost some health.":
                            damage = random.randint(5, 15)
                            player.take_damage(damage)
                            print(f"You lost {damage} health.")
                            auto_save(player)  # AUTOSAVE
                            if player.health <= 0:
                                print("You have died from the trap!")
                                revive_player(player)
                            
                            pass
                        else:
                            pass

                        while True:
                            print("\nWhat would you like to do next?")
                            print("1. Explore again")
                            print("2. Stats")
                            print("3. Potion")
                            print("4. Inventory")
                            print("5. equipment")
                            print("q. Back")
                            sub_choice = input("Enter your choice: ")
                            if sub_choice == '1':
                                break  # keluar dari inner loop, lanjut explore lagi
                            elif sub_choice == '2':
                                player.show_stats()
                            elif sub_choice == '3':
                                if not player.potions:
                                    print("You have no potions!")
                                    input("Press Enter to continue...")
                                    continue
                                print("Available potions:")
                                for idx, (potion, qty) in enumerate(player.potions.items(), 1):
                                    effect = []
                                    pinfo = Shop().potions.get(potion, {})
                                    if pinfo.get("heal", 0) > 0:
                                        effect.append(f"Heal {pinfo['heal']}")
                                    if pinfo.get("mana", 0) > 0:
                                        effect.append(f"Mana +{pinfo['mana']}")
                                    print(f"{idx}. {potion} (Qty: {qty}) - {' & '.join(effect)}")
                                potion_choice = input("Choose a potion by number: ")
                                if potion_choice.isdigit() and 1 <= int(potion_choice) <= len(player.potions):
                                    potion_name = list(player.potions.keys())[int(potion_choice)-1]
                                    if player.potions[potion_name] > 0:
                                        pinfo = Shop().potions[potion_name]
                                        if pinfo.get("heal", 0) > 0:
                                            healed = player.heal(pinfo['heal'])
                                            print(f"You healed {healed} health! ({player.health}/{player.max_health})")
                                        if pinfo.get("mana", 0) > 0:
                                            restored = player.restore_mana(pinfo['mana'])
                                            print(f"You restored {restored} mana! ({player.mana}/{player.max_mana})")
                                        player.potions[potion_name] -= 1
                                        if player.potions[potion_name] == 0:
                                            del player.potions[potion_name]
                                        auto_save(player)  # AUTOSAVE
                                    else:
                                        print("You don't have that potion.")
                                input("Press Enter to continue...")
                            elif sub_choice == '4':
                                player.show_inventory(shop)
                            elif sub_choice == '5':
                                player.manage_equipment(shop)
                                input("Press Enter to return to the main menu...")
                            elif sub_choice == 'q':
                                exit_explore = True
                                break
                            else:
                                print("Invalid choice. Try again.")
                        if 'exit_explore' in locals() and exit_explore:
                            del exit_explore
                            break
                        else:
                            print("Invalid choice. Try again.")
                            
                elif explore_choice == '2':
                    while True:
                        outcome = cavefate()
                        os.system('cls')
                        print(outcome)
                        
                        if outcome == "You found something!":
                            loot = random.choice(get_cave_loot())
                            add_loot_or_potion(player, loot)
                            
                        elif outcome == "You found a small treasure!":
                            gold_found = random.randint(5, 20)
                            print(f"You found {gold_found} gold!")
                            player.gold += gold_found
                            
                        elif outcome == "A wild monster appear!":
                            monster = random.choice(cave_monsters())
                            print(f"A wild {monster.name} appears!\n")
                            battle(player, monster)
                            
                        elif outcome == "You fell into a trap and lost some health.":
                            damage = random.randint(5, 15)
                            player.take_damage(damage)
                            print(f"You lost {damage} health.")
                            
                            pass
                        else:
                            pass

                        while True:
                            print("\nWhat would you like to do next?")
                            print("1. Explore again")
                            print("2. Stats")
                            print("3. Potion")
                            print("4. Inventory")
                            print("5. equipment")
                            print("q. Back")
                            sub_choice = input("Enter your choice: ")
                            if sub_choice == '1':
                                break  # keluar dari inner loop, lanjut explore lagi
                            elif sub_choice == '2':
                                player.show_stats()
                            elif sub_choice == '3':
                                if not player.potions:
                                    print("You have no potions!")
                                    input("Press Enter to continue...")
                                    continue
                                print("Available potions:")
                                for idx, (potion, qty) in enumerate(player.potions.items(), 1):
                                    effect = []
                                    pinfo = Shop().potions.get(potion, {})
                                    if pinfo.get("heal", 0) > 0:
                                        effect.append(f"Heal {pinfo['heal']}")
                                    if pinfo.get("mana", 0) > 0:
                                        effect.append(f"Mana +{pinfo['mana']}")
                                    print(f"{idx}. {potion} (Qty: {qty}) - {' & '.join(effect)}")
                                potion_choice = input("Choose a potion by number: ")
                                if potion_choice.isdigit() and 1 <= int(potion_choice) <= len(player.potions):
                                    potion_name = list(player.potions.keys())[int(potion_choice)-1]
                                    if player.potions[potion_name] > 0:
                                        pinfo = Shop().potions[potion_name]
                                        if pinfo.get("heal", 0) > 0:
                                            healed = player.heal(pinfo['heal'])
                                            print(f"You healed {healed} health! ({player.health}/{player.max_health})")
                                        if pinfo.get("mana", 0) > 0:
                                            restored = player.restore_mana(pinfo['mana'])
                                            print(f"You restored {restored} mana! ({player.mana}/{player.max_mana})")
                                        player.potions[potion_name] -= 1
                                        if player.potions[potion_name] == 0:
                                            del player.potions[potion_name]
                                    else:
                                        print("You don't have that potion.")
                                input("Press Enter to continue...")
                            elif sub_choice == '4':
                                player.show_inventory(shop)

                            elif sub_choice == '5':
                                player.manage_equipment(shop)
                                input("Press Enter to return to the main menu...")
                            elif sub_choice == 'q':
                                exit_explore = True
                                break
                            else:
                                print("Invalid choice. Try again.")
                        if 'exit_explore' in locals() and exit_explore:
                            del exit_explore
                            break
                        else:
                            print("Invalid choice. Try again.")
                    
                elif explore_choice == '3':
                    while True:
                        outcome = mountainfate()
                        os.system('cls')
                        print(outcome)
                        if outcome == "You found something!":
                            loot = random.choice(get_mountain_loot())
                            add_loot_or_potion(player, loot)
                        elif outcome == "You found a small treasure!":
                            gold_found = random.randint(5, 20)
                            print(f"You found {gold_found} gold!")
                            player.gold += gold_found
                        elif outcome == "A wild monster appear!":
                            monster = random.choice(mountain_monsters())
                            print(f"A wild {monster.name} appears!\n")
                            battle(player, monster)
                        elif outcome == "You fell into a trap and lost some health.":
                            damage = random.randint(5, 15)
                            player.take_damage(damage)
                            print(f"You lost {damage} health.")
                            pass
                        else:
                            pass

                        while True:
                            print("\nWhat would you like to do next?")
                            print("1. Explore again")
                            print("2. Stats")
                            print("3. Potion")
                            print("4. Inventory")
                            print("5. equipment")
                            print("q. Back")
                            sub_choice = input("Enter your choice: ")
                            if sub_choice == '1':
                                break  # keluar dari inner loop, lanjut explore lagi
                            elif sub_choice == '2':
                                player.show_stats()
                            elif sub_choice == '3':
                                if not player.potions:
                                    print("You have no potions!")
                                    input("Press Enter to continue...")
                                    continue
                                print("Available potions:")
                                for idx, (potion, qty) in enumerate(player.potions.items(), 1):
                                    effect = []
                                    pinfo = Shop().potions.get(potion, {})
                                    if pinfo.get("heal", 0) > 0:
                                        effect.append(f"Heal {pinfo['heal']}")
                                    if pinfo.get("mana", 0) > 0:
                                        effect.append(f"Mana +{pinfo['mana']}")
                                    print(f"{idx}. {potion} (Qty: {qty}) - {' & '.join(effect)}")
                                potion_choice = input("Choose a potion by number: ")
                                if potion_choice.isdigit() and 1 <= int(potion_choice) <= len(player.potions):
                                    potion_name = list(player.potions.keys())[int(potion_choice)-1]
                                    if player.potions[potion_name] > 0:
                                        pinfo = Shop().potions[potion_name]
                                        if pinfo.get("heal", 0) > 0:
                                            healed = player.heal(pinfo['heal'])
                                            print(f"You healed {healed} health! ({player.health}/{player.max_health})")
                                        if pinfo.get("mana", 0) > 0:
                                            restored = player.restore_mana(pinfo['mana'])
                                            print(f"You restored {restored} mana! ({player.mana}/{player.max_mana})")
                                        player.potions[potion_name] -= 1
                                        if player.potions[potion_name] == 0:
                                            del player.potions[potion_name]
                                    else:
                                        print("You don't have that potion.")
                                input("Press Enter to continue...")
                            elif sub_choice == '4':
                                player.show_inventory(shop)
                            elif sub_choice == '5':
                                player.manage_equipment(shop)
                                input("Press Enter to return to the main menu...")
                            elif sub_choice == 'q':
                                exit_explore = True
                                break
                            else:
                                print("Invalid choice. Try again.")
                        if 'exit_explore' in locals() and exit_explore:
                            del exit_explore
                            break
                        else:
                            print("Invalid choice. Try again.")
                elif explore_choice == 'q':
                    break
                else:
                    print("Invalid choice. Try again.")
        elif main_choice == '2':
            while True:
                os.system('cls')
                print("\n=== Dungeon Menu ===")
                print(f"Current floor: {player.floor}")
                print("1. Battle a Monster")
                print("2. Inventory")
                print("3. Potion")
                print("4. Stats")
                print("5. equipment")
                print("q. Exit the dungeon")
                choice = input("Enter your choice: ")

                if choice == "1":
                    monster = get_monster_for_floor(player.floor)
                    print(f"A wild {monster.name} appears!\n")
                    battle(player, monster)
                    input("Press Enter to return to the dungeon menu...")
                elif choice == '2':
                    player.show_inventory(shop)
                    input("Press Enter to return to the dungeon menu...")
                elif choice == '3':
                    if player.gold >= 10:
                        player.gold -= 10
                        healed = player.heal(20)
                        print(f"You healed {healed} HP. ({player.health}/{player.max_health})")
                    else:
                        print("Not enough gold to heal.")
                    input("Press Enter to return to the dungeon menu...")
                elif choice == '4':
                    player.show_stats()
                    input("Press Enter to return to the dungeon menu...")
                elif choice == '5':
                    player.manage_equipment(shop)
                    input("Press Enter to return to the main menu...")
                elif choice == 'q':
                    print("You exit the dungeon and return to the main menu.")
                    break
                else:
                    print("Invalid choice. Try again.")
                    input("Press Enter to continue...")

        elif main_choice == '3':
            print("\n=== Town Menu ===")
            print("Welcome to the Town!")
            while True:
                print("1. Shop")
                print("2. Inn (Heal)")
                print("q. Back to Main Menu")
                town_choice = input("Enter your choice: ")
                if town_choice == '1':
                    while True:
                        os.system('cls')
                        print("=== Shop Menu ===")
                        print("1. Buy Items")
                        print("2. Buy Potions")
                        print("q. Back to Town Menu")
                        shop_choice = input("Enter your choice: ")
                        if shop_choice == '1':
                            items = shop.display_items()
                            item_choice = input("Enter the item number to buy or 'b' to go back: ")
                            if item_choice.lower() == 'b':
                                continue
                            if item_choice.isdigit() and 1 <= int(item_choice) <= len(items):
                                item_name = items[int(item_choice)-1]
                                shop.buy_item(player, item_name)
                            else:
                                print("Invalid choice.")
                            input("Press Enter to continue...")
                        elif shop_choice == '2':
                            potions = shop.display_potions()
                            potion_choice = input("Enter the potion number to buy or 'b' to go back: ")
                            if potion_choice.lower() == 'b':
                                continue
                            if potion_choice.isdigit() and 1 <= int(potion_choice) <= len(potions):
                                potion_name = potions[int(potion_choice)-1]
                                shop.buy_potion(player, potion_name)
                        elif shop_choice == 'q':
                            break 
                        else:
                            print("Invalid choice.")
                            input("Press Enter to continue...")
                elif town_choice == '2':
                    heal_cost = 30
                    print(f"The inn will heal you to full health and mana for {heal_cost} gold.")
                    if player.gold >= heal_cost:
                        player.gold -= heal_cost
                        player.health = player.max_health
                        player.mana = player.max_mana
                        print("You are fully healed!")
                        auto_save(player)  # AUTOSAVE
                    else:
                        print("Not enough gold to heal.")
                        input("Press Enter to continue...")
                elif town_choice == 'q':
                         break
                else:
                    print("Invalid choice. Try again.")
                    
        elif main_choice == '4':
            player.show_inventory(shop)
            input("Press Enter to return to the main menu...")
        elif main_choice == '5':
            player.show_stats()
            input("Press Enter to return to the main menu...")
        elif main_choice == '6':
            save_game(player)
            input("Press Enter to return to the main menu...")
        elif main_choice == '7':
            player = load_game()
            input("Press Enter to return to the main menu...")
        elif main_choice == '8':
            show_crafting_menu(player)
            input("Press Enter to return to the main menu...")
        elif main_choice == '9':
            # Equipment manager (equip / unequip)
            player.manage_equipment(shop)
            input("Press Enter to return to the main menu...")
        elif main_choice == 'q':
            print("Thanks for playing! Goodbye.")
            break
        else:
            print("Invalid choice. Try again.")
            input("Press Enter to continue...")