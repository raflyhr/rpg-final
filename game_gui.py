import sys
import json
import os
import random
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QListWidget, QListWidgetItem, QDialog, QComboBox, QSpinBox,
    QTabWidget, QProgressBar, QScrollArea, QMessageBox, QLineEdit, QTextEdit,
    QGroupBox, QSplitter, QFrame
)
from PyQt5.QtCore import Qt, QSize, pyqtSignal, QTimer, QPointF, QPropertyAnimation, QEasingCurve, QRect, QPoint
from PyQt5.QtGui import QFont, QColor, QPixmap, QIcon, QPalette, QBrush, QLinearGradient

# Import game classes dari original script
import importlib.util

# Ensure we can import contoh.py regardless of CWD if it's in the same dir
current_dir = os.path.dirname(os.path.abspath(__file__))
contoh_path = os.path.join(current_dir, "contoh.py")

spec = importlib.util.spec_from_file_location("contoh", contoh_path)
game_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(game_module)

# Alias untuk kemudahan akses
Player = game_module.Player
Shop = game_module.Shop
Monster = game_module.Monster
CRAFTING_RECIPES = game_module.CRAFTING_RECIPES
CHARACTER_CLASSES = game_module.CHARACTER_CLASSES
SAVE_FILE = game_module.SAVE_FILE
auto_save = game_module.auto_save
save_game = game_module.save_game
load_game = game_module.load_game
battle = game_module.battle
create_monster_from_db = game_module.create_monster_from_db
get_monster_for_floor = game_module.get_monster_for_floor
revive_player = game_module.revive_player

# ============================================================================
# DARK FANTASY THEME STYLESHEET
# ============================================================================

DARK_THEME = """
QMainWindow, QDialog {
    background-color: #1a1a1a;
    color: #e0e0e0;
}

QWidget {
    font-family: 'Segoe UI', 'Verdana', sans-serif;
    font-size: 14px;
    color: #d0d0d0;
}

QGroupBox {
    border: 1px solid #444;
    border-radius: 6px;
    margin-top: 1.2em;
    padding-top: 10px;
    background-color: #252525;
}

QGroupBox:title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 5px;
    color: #ffd700; /* Gold */
    font-weight: bold;
}

QPushButton {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #4a4a4a, stop:1 #2a2a2a);
    border: 1px solid #5a5a5a;
    border-radius: 4px;
    color: #ffffff;
    padding: 8px 16px;
    min-width: 80px;
    font-weight: bold;
}

QPushButton:hover {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #5a5a5a, stop:1 #3a3a3a);
    border: 1px solid #7a7a7a;
}

QPushButton:pressed {
    background-color: #222;
    border: 1px solid #111;
}

QProgressBar {
    border: 1px solid #444;
    border-radius: 4px;
    text-align: center;
    background-color: #111;
    color: white;
    font-weight: bold;
    height: 20px;
}

QProgressBar::chunk {
    border-radius: 3px;
}

QTabWidget::pane {
    border: 1px solid #444;
    background-color: #252525;
}

QTabBar::tab {
    background: #333;
    border: 1px solid #444;
    color: #aaa;
    padding: 8px 12px;
    border-bottom: none;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
    margin-right: 2px;
}

QTabBar::tab:selected {
    background: #444;
    color: #ffd700;
    border-bottom: 2px solid #ffd700;
}

QListWidget {
    background-color: #1e1e1e;
    border: 1px solid #444;
    border-radius: 4px;
    color: #ddd;
}

QListWidget::item {
    padding: 5px;
}

QListWidget::item:selected {
    background-color: #3d3d3d;
    color: #ffd700;
    border-left: 3px solid #ffd700;
}

QTextEdit {
    background-color: #111;
    border: 1px solid #444;
    border-radius: 4px;
    color: #ddd;
    font-family: 'Consolas', 'Courier New', monospace;
}

QLabel {
    color: #e0e0e0;
}

QLineEdit {
    background-color: #333;
    border: 1px solid #555;
    padding: 5px;
    color: white;
    border-radius: 3px;
}

QComboBox {
    background-color: #333;
    border: 1px solid #555;
    padding: 5px;
    color: white;
    border-radius: 3px;
}

QComboBox QAbstractItemView {
    background-color: #333;
    color: white;
    selection-background-color: #555;
    selection-color: #ffd700;
}
"""

# HTML Colors for Logs context
COLOR_DAMAGE = "#ff4444"
COLOR_HEAL = "#44ff44"
COLOR_GOLD = "#ffd700"
COLOR_ITEM = "#00bfff"
COLOR_MONSTER = "#ff8800"
COLOR_SYSTEM = "#aaaaaa"

class FloatingDamage(QLabel):
    """Floating damage text animation"""
    def __init__(self, text, parent, pos, color="#ff4444", size=24):
        super().__init__(text, parent)
        self.setStyleSheet(f"color: {color}; font-weight: bold; font-size: {size}px; background: transparent;")
        self.adjustSize()
        self.move(pos)
        self.show()

        # Animation: Move Up and Fade
        self.anim = QPropertyAnimation(self, b"pos")
        self.anim.setDuration(1200)
        self.anim.setStartValue(pos)
        self.anim.setEndValue(QPoint(pos.x(), pos.y() - 80))
        self.anim.setEasingCurve(QEasingCurve.OutBack)
        self.anim.finished.connect(self.deleteLater)
        self.anim.start()

class CharacterCreationDialog(QDialog):
    """Dialog untuk membuat karakter baru"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.initUI()
        self.player = None

    def initUI(self):
        self.setWindowTitle("Create Character")
        self.setFixedSize(400, 300)
        layout = QVBoxLayout()
        layout.setSpacing(15)

        # Title
        title = QLabel("Begin Your Adventure")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #ffd700; margin-bottom: 15px;")
        layout.addWidget(title)

        # Form
        form_layout = QVBoxLayout()
        
        form_layout.addWidget(QLabel("Character Name:"))
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter your hero's name...")
        form_layout.addWidget(self.name_input)

        form_layout.addWidget(QLabel("Choose Class:"))
        self.class_combo = QComboBox()
        self.class_combo.addItems(CHARACTER_CLASSES.keys())
        form_layout.addWidget(self.class_combo)
        
        layout.addLayout(form_layout)
        layout.addStretch()

        # Buttons
        button_layout = QHBoxLayout()
        create_btn = QPushButton("Create Hero")
        create_btn.setStyleSheet("""
            QPushButton {
                background-color: #2e7d32; 
                font-size: 16px; 
                padding: 10px;
            }
            QPushButton:hover { background-color: #388e3c; }
        """)
        cancel_btn = QPushButton("Cancel")
        
        create_btn.clicked.connect(self.create_character)
        cancel_btn.clicked.connect(self.reject)
        
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(create_btn)
        layout.addLayout(button_layout)

        self.setLayout(layout)

    def create_character(self):
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Error", "Please enter a character name!")
            return

        class_name = self.class_combo.currentText()
        char_class = CHARACTER_CLASSES[class_name]

        self.player = Player(
            name=name,
            klass=char_class.name,
            health=char_class.base_health,
            attack=char_class.base_attack
        )
        self.accept()


class StatsPanel(QGroupBox):
    """Panel untuk menampilkan stats pemain"""
    def __init__(self):
        super().__init__("Character Status")
        self.player = None
        self.initUI()

    def initUI(self):
        layout = QVBoxLayout()
        layout.setSpacing(10)

        # Text Stats
        self.stats_label = QLabel("No Character Loaded")
        self.stats_label.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        self.stats_label.setStyleSheet("font-weight: bold; line-height: 1.4;")
        layout.addWidget(self.stats_label)

        # Bars
        # Health
        layout.addWidget(QLabel("Health"))
        self.health_bar = QProgressBar()
        self.health_bar.setStyleSheet("QProgressBar::chunk { background-color: #d32f2f; }")
        self.health_bar.setFormat("%v/%m")
        layout.addWidget(self.health_bar)

        # Mana
        layout.addWidget(QLabel("Mana"))
        self.mana_bar = QProgressBar()
        self.mana_bar.setStyleSheet("QProgressBar::chunk { background-color: #1976d2; }")
        self.mana_bar.setFormat("%v/%m")
        layout.addWidget(self.mana_bar)

        # XP
        layout.addWidget(QLabel("Experience"))
        self.xp_bar = QProgressBar()
        self.xp_bar.setStyleSheet("QProgressBar::chunk { background-color: #fbc02d; }")
        self.xp_bar.setFormat("%v/%m")
        layout.addWidget(self.xp_bar)

        layout.addStretch()
        self.setLayout(layout)

    def update_stats(self, player):
        self.player = player
        
        # Update text with rich formatting
        stats_text = f"""
        <table border="0" cellpadding="2">
            <tr><td><b>Name:</b></td><td>{player.name}</td></tr>
            <tr><td><b>Class:</b></td><td>{player.klass}</td></tr>
            <tr><td><b>Level:</b></td><td>{player.level}</td></tr>
            <tr><td><b>Gold:</b></td><td style="color: #ffd700;">{player.gold} 💰</td></tr>
            <tr><td><b>Floor:</b></td><td>{player.floor}</td></tr>
            <tr><td><b>Attack:</b></td><td>{player.attack} ⚔️</td></tr>
        </table>
        """
        self.stats_label.setText(stats_text)

        # Update bars
        self.health_bar.setMaximum(player.max_health)
        self.health_bar.setValue(max(0, player.health))

        self.mana_bar.setMaximum(player.max_mana)
        self.mana_bar.setValue(player.mana)

        xp_needed = player.get_xp_for_next_level()
        self.xp_bar.setMaximum(xp_needed)
        self.xp_bar.setValue(min(player.xp, xp_needed))


class InventoryPanel(QWidget):
    """Panel untuk manage inventory"""
    def __init__(self, shop):
        super().__init__()
        self.player = None
        self.shop = shop
        self.initUI()

    def initUI(self):
        layout = QVBoxLayout()
        # Tabs for different inventory categories
        self.tabs = QTabWidget()

        # Items tab
        self.items_list = QListWidget()
        self.tabs.addTab(self.items_list, "Items")

        # Potions tab
        self.potions_list = QListWidget()
        self.tabs.addTab(self.potions_list, "Potions")

        # Materials tab
        self.materials_list = QListWidget()
        self.tabs.addTab(self.materials_list, "Materials")

        # Equipment tab (Equipped Items)
        self.equipment_list = QListWidget()
        self.tabs.addTab(self.equipment_list, "Equipped")

        layout.addWidget(self.tabs)
        self.setLayout(layout)

    def update_inventory(self, player):
        self.player = player

        # Update items
        self.items_list.clear()
        if not player.inventory:
            self.items_list.addItem("No items")
        for item in player.inventory:
            # Try to get item info for better display
            info = self.shop.items.get(item, {})
            typ = info.get("type", "misc")
            self.items_list.addItem(f"{item} [{typ}]")

        # Update potions
        self.potions_list.clear()
        if not player.potions:
             self.potions_list.addItem("No potions")
        for potion, qty in player.potions.items():
            self.potions_list.addItem(f"{potion} x{qty}")

        # Update materials
        self.materials_list.clear()
        if not player.materials:
             self.materials_list.addItem("No materials")
        for material, qty in player.materials.items():
            self.materials_list.addItem(f"{material} x{qty}")

        # Update equipment
        self.equipment_list.clear()
        for slot, item in player.equipment.items():
            status = f"<span style='color:{COLOR_GOLD}'>{item}</span>" if item else "<span style='color:#666'>Empty</span>"
            display_text = f"{slot.capitalize()}: {item if item else 'Empty'}"
            self.equipment_list.addItem(display_text)


class ShopPanel(QWidget):
    """Panel untuk belanja"""
    def __init__(self, shop):
        super().__init__()
        self.shop = shop
        self.player = None
        self.initUI()

    def initUI(self):
        layout = QVBoxLayout()

        # Tabs
        self.tabs = QTabWidget()

        # Items tab
        self.items_list = QListWidget()
        self.items_list.itemDoubleClicked.connect(self.buy_item)
        self.items_list.setToolTip("Double click to buy item")
        self.tabs.addTab(self.items_list, "Equipment & Weapons")

        # Potions tab
        self.potions_list = QListWidget()
        self.potions_list.itemDoubleClicked.connect(self.buy_potion)
        self.potions_list.setToolTip("Double click to buy potion")
        self.tabs.addTab(self.potions_list, "Consumables")

        layout.addWidget(self.tabs)

        # Info
        self.info_label = QLabel("<i>Double click an item to purchase it.</i>")
        self.info_label.setAlignment(Qt.AlignCenter)
        self.info_label.setStyleSheet("color: #888;")
        layout.addWidget(self.info_label)

        self.setLayout(layout)
        self.refresh_shop()

    def refresh_shop(self):
        # Items
        self.items_list.clear()
        for name, info in sorted(self.shop.items.items()):
            text = f"{name} - {info['price']} gold | ATK: +{info['attack']}, HP: +{info['health']}"
            self.items_list.addItem(text)

        # Potions
        self.potions_list.clear()
        for name, info in sorted(self.shop.potions.items()):
            text = f"{name} - {info['price']} gold"
            self.potions_list.addItem(text)

    def buy_item(self):
        if not self.player:
            QMessageBox.warning(self, "Error", "No player loaded")
            return

        item = self.items_list.currentItem()
        if not item:
            return

        item_name = item.text().split(" - ")[0]
        
        # Confirmation
        box = QMessageBox()
        box.setText(f"Buy {item_name}?")
        box.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        if box.exec_() == QMessageBox.No:
            return

        if self.player.buy_item(item_name, self.shop):
            QMessageBox.information(self, "Success", f"Bought {item_name}!")
            auto_save(self.player)
        else:
            QMessageBox.warning(self, "Failed", "Not enough gold or inventory full")

    def buy_potion(self):
        if not self.player:
            QMessageBox.warning(self, "Error", "No player loaded")
            return

        potion = self.potions_list.currentItem()
        if not potion:
            return

        potion_name = potion.text().split(" - ")[0]
        
        # Confirmation
        box = QMessageBox()
        box.setText(f"Buy {potion_name}?")
        box.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        if box.exec_() == QMessageBox.No:
            return
            
        self.player.buy_potion(potion_name, self.shop)
        auto_save(self.player)
        QMessageBox.information(self, "Success", f"Bought {potion_name}!")


# SkillDialog required for BattleWindow
class SkillDialog(QDialog):
    def __init__(self, skills, parent=None):
        super().__init__(parent)
        self.skills = skills
        self.selected = None
        self.initUI()
        
    def initUI(self):
        self.setWindowTitle("Select Skill")
        layout = QVBoxLayout()
        
        self.list = QListWidget()
        for s in self.skills:
            name = s.get("name", "Unknown")
            cost = s.get("mana_cost", s.get("mana", 0))
            dmg = s.get("damage", 0)
            layout.addWidget(QLabel(f"{name} (Mana: {cost}, Dmg: {dmg})"))
            self.list.addItem(f"{name} - {cost} MP")
            
        layout.addWidget(self.list)
        
        btn = QPushButton("Use")
        btn.clicked.connect(self.select_skill)
        layout.addWidget(btn)
        
        self.setLayout(layout)
        
    def select_skill(self):
        if self.list.currentRow() >= 0:
            self.selected = self.list.currentRow()
            self.accept()

class BattleWindow(QDialog):
    """Window untuk battle with Animations"""
    def __init__(self, player, monster, shop, parent=None):
        super().__init__(parent)
        self.player = player
        self.monster = monster
        self.shop = shop
        self.initUI()

    def initUI(self):
        self.setWindowTitle(f"Battle: {self.player.name} vs {self.monster.name}")
        self.resize(700, 500)
        
        layout = QVBoxLayout()
        layout.setSpacing(20)

        # Main frame to allow shaking
        self.content_frame = QFrame()
        layout.addWidget(self.content_frame)
        
        content_layout = QVBoxLayout(self.content_frame)

        # --- Top Area: Battle Status ---
        status_frame = QFrame()
        status_frame.setStyleSheet("background-color: #222; border-radius: 8px; padding: 10px;")
        status_layout = QHBoxLayout(status_frame)
        status_layout.setAlignment(Qt.AlignCenter)

        # === Player Column (Left) ===
        player_group = QVBoxLayout()
        player_group.setAlignment(Qt.AlignCenter)
        
        # Player Image
        self.player_image = QLabel()
        self.player_image.setAlignment(Qt.AlignCenter)
        self.player_image.setFixedSize(120, 120)
        self.player_image.setStyleSheet("border: 2px solid #4CAF50; background-color: #000; border-radius: 8px;")
        
        # Load Player Image
        p_img_map = {
            "Warrior": "warrior.png", 
            "Mage": "mage.png", 
            "Archer": "archer.png"
        }
        p_img_name = p_img_map.get(self.player.klass, "warrior.png")
        p_img_path = os.path.join(os.path.dirname(__file__), "images", p_img_name)
        
        if os.path.exists(p_img_path):
            pix = QPixmap(p_img_path)
            self.player_image.setPixmap(pix.scaled(120, 120, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else:
             self.player_image.setText(self.player.klass)

        player_group.addWidget(self.player_image)

        # Player Name
        p_name = QLabel(f"{self.player.name}")
        p_name.setAlignment(Qt.AlignCenter)
        p_name.setStyleSheet("font-size: 18px; font-weight: bold; color: #4CAF50; margin-top: 5px;")
        player_group.addWidget(p_name)
        
        # Player HP Bar
        self.player_health_bar = QProgressBar()
        self.player_health_bar.setFixedWidth(150)
        self.player_health_bar.setStyleSheet("QProgressBar { border: 1px solid #444; border-radius: 4px; background: #333; height: 15px; text-align: center; } QProgressBar::chunk { background-color: #4CAF50; }")
        self.player_health_bar.setMaximum(self.player.max_health)
        self.player_health_bar.setValue(self.player.health)
        self.player_health_bar.setFormat("%v/%m HP")
        player_group.addWidget(self.player_health_bar)
        
        status_layout.addLayout(player_group)

        # === VS Column (Center) ===
        vs_container = QVBoxLayout()
        vs_container.setAlignment(Qt.AlignCenter)
        vs_label = QLabel("VS")
        vs_label.setAlignment(Qt.AlignCenter)
        vs_label.setStyleSheet("font-size: 32px; font-weight: bold; color: #666; font-family: 'Impact';")
        vs_container.addWidget(vs_label)
        status_layout.addLayout(vs_container)

        # === Monster Column (Right) ===
        monster_group = QVBoxLayout()
        monster_group.setAlignment(Qt.AlignCenter)
        
        # Monster Image
        self.monster_image = QLabel()
        self.monster_image.setAlignment(Qt.AlignCenter)
        self.monster_image.setFixedSize(140, 140) # Slightly larger for monster
        self.monster_image.setStyleSheet("border: 2px solid #f44336; background-color: #000; border-radius: 8px;")
        
        # Load Image logic - Expanded Mapping
        # Load Image logic - Expanded Mapping
        img_map = {
            # Dragons/Bosses
            "Dragon": "dragon.png", 
            "Wyvern": "wyvern.png" if os.path.exists(os.path.join(os.path.dirname(__file__), "images", "wyvern.png")) else "dragon.png",
            "Hydra": "hydra.png" if os.path.exists(os.path.join(os.path.dirname(__file__), "images", "hydra.png")) else "dragon.png", 
            "Demon": "demon.png" if os.path.exists(os.path.join(os.path.dirname(__file__), "images", "demon.png")) else "dragon.png",
            "Ancient Spirit": "ancient_spirit.png" if os.path.exists(os.path.join(os.path.dirname(__file__), "images", "ancient_spirit.png")) else "dragon.png",
            "Vampire": "vampire.png" if os.path.exists(os.path.join(os.path.dirname(__file__), "images", "vampire.png")) else "dragon.png",
            "Witch": "witch.png" if os.path.exists(os.path.join(os.path.dirname(__file__), "images", "witch.png")) else "dragon.png",
            
            # Goblins/Orcs/Humanoids
            "Goblin": "goblin.png", 
            "Orc": "orc.png" if os.path.exists(os.path.join(os.path.dirname(__file__), "images", "orc.png")) else "goblin.png",
            "Troll": "troll.png" if os.path.exists(os.path.join(os.path.dirname(__file__), "images", "troll.png")) else "goblin.png",
            "Lizardman": "lizardman.png" if os.path.exists(os.path.join(os.path.dirname(__file__), "images", "lizardman.png")) else "goblin.png",
            "Dark Knight": "dark_knight.png" if os.path.exists(os.path.join(os.path.dirname(__file__), "images", "dark_knight.png")) else "goblin.png",
            
            # Beasts
            "Wolf": "wolf.png" if os.path.exists(os.path.join(os.path.dirname(__file__), "images", "wolf.png")) else "goblin.png",
            "Rat": "rat.png" if os.path.exists(os.path.join(os.path.dirname(__file__), "images", "rat.png")) else "goblin.png",
            "Bat": "bat.png" if os.path.exists(os.path.join(os.path.dirname(__file__), "images", "bat.png")) else "rat.png", 
            "Slime": "slime.png" if os.path.exists(os.path.join(os.path.dirname(__file__), "images", "slime.png")) else "goblin.png",
            "Eagle": "eagle.png" if os.path.exists(os.path.join(os.path.dirname(__file__), "images", "eagle.png")) else "goblin.png",
            "Yeti": "yeti.png" if os.path.exists(os.path.join(os.path.dirname(__file__), "images", "yeti.png")) else "troll.png",
            "Harpy": "harpy.png" if os.path.exists(os.path.join(os.path.dirname(__file__), "images", "harpy.png")) else "goblin.png",
            "Spider": "spider.png" if os.path.exists(os.path.join(os.path.dirname(__file__), "images", "spider.png")) else "rat.png",
            "Mountain Goat": "mountain_goat.png" if os.path.exists(os.path.join(os.path.dirname(__file__), "images", "mountain_goat.png")) else "wolf.png",
            "Skeleton": "skeleton.png" if os.path.exists(os.path.join(os.path.dirname(__file__), "images", "skeleton.png")) else "goblin.png"
        }
        
        img_name = img_map.get(self.monster.name, "goblin.png") 
        img_path = os.path.join(os.path.dirname(__file__), "images", img_name)
        
        if os.path.exists(img_path):
            pixmap = QPixmap(img_path)
            self.monster_image.setPixmap(pixmap.scaled(140, 140, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else:
            self.monster_image.setText(self.monster.name)
            
        monster_group.addWidget(self.monster_image)

        # Monster Name
        m_name = QLabel(f"{self.monster.name}")
        m_name.setAlignment(Qt.AlignCenter)
        m_name.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {COLOR_MONSTER}; margin-top: 5px;")
        monster_group.addWidget(m_name)
        
        # Monster HP Bar
        self.monster_health_bar = QProgressBar()
        self.monster_health_bar.setFixedWidth(150)
        self.monster_health_bar.setStyleSheet("QProgressBar { border: 1px solid #444; border-radius: 4px; background: #333; height: 15px; text-align: center; } QProgressBar::chunk { background-color: #f44336; }")
        self.monster_health_bar.setMaximum(self.monster.health)
        self.monster_health_bar.setValue(self.monster.health)
        self.monster_health_bar.setFormat("%v/%m HP")
        monster_group.addWidget(self.monster_health_bar)
        
        status_layout.addLayout(monster_group)

        content_layout.addWidget(status_frame)

        # --- Middle Area: Battle Log ---
        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setStyleSheet("font-size: 13px; line-height: 1.4;")
        content_layout.addWidget(self.log)

        # --- Bottom Area: Actions ---
        actions_frame = QFrame()
        actions_frame.setStyleSheet("background-color: #252525; border-radius: 8px; padding: 10px;")
        actions_layout = QHBoxLayout(actions_frame)

        btn_style = "QPushButton { font-size: 14px; min-height: 40px; }"

        attack_btn = QPushButton("⚔️ Attack")
        attack_btn.setStyleSheet(btn_style)
        attack_btn.clicked.connect(self.attack)
        
        skill_btn = QPushButton("✨ Skill")
        skill_btn.setStyleSheet(btn_style)
        skill_btn.clicked.connect(self.use_skill)
        
        potion_btn = QPushButton("🧪 Potion")
        potion_btn.setStyleSheet(btn_style)
        potion_btn.clicked.connect(self.use_potion)
        
        flee_btn = QPushButton("🏃 Flee")
        flee_btn.setStyleSheet("""
            QPushButton { background-color: #555; }
            QPushButton:hover { background-color: #666; }
        """)
        flee_btn.clicked.connect(self.flee)

        actions_layout.addWidget(attack_btn)
        actions_layout.addWidget(skill_btn)
        actions_layout.addWidget(potion_btn)
        actions_layout.addWidget(flee_btn)
        
        content_layout.addWidget(actions_frame)

        # Flash Overlay (Hidden by default)
        self.flash_overlay = QLabel(self)
        self.flash_overlay.setStyleSheet("background-color: rgba(255, 0, 0, 100);")
        self.flash_overlay.hide()
        self.flash_overlay.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.flash_overlay.resize(self.size())

        self.setLayout(layout)
        self.log_html(f"Battle started with <b style='color:{COLOR_MONSTER}'>{self.monster.name}</b>!")
        self.log_html(f"<i>Level {self.player.floor} Monster</i>")

    def resizeEvent(self, event):
        self.flash_overlay.resize(self.size())
        super().resizeEvent(event)

    def log_html(self, msg):
        self.log.append(msg)
        scrollbar = self.log.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def spawn_damage_text(self, amount, is_player=False, color=None):
        if amount <= 0: return
        
        # Position logic
        if is_player:
            # Player is on left
            x_pos = 100 + random.randint(-20, 20)
            y_pos = 150
            if not color: color = "#ff4444" # Red for player hurt
        else:
            # Monster is on right
            x_pos = self.width() - 150 + random.randint(-20, 20)
            y_pos = 150
            if not color: color = "#dddddd" # White/Grey for monster hurt

        FloatingDamage(f"-{amount}", self, QPoint(x_pos, y_pos), color=color)

    def shake_window(self):
        """Shake animation for the window/content"""
        anim = QPropertyAnimation(self.content_frame, b"pos")
        anim.setDuration(100)
        anim.setLoopCount(3)
        
        start_pos = self.content_frame.pos()
        # Keyframes
        anim.setKeyValueAt(0, start_pos)
        anim.setKeyValueAt(0.25, QPoint(start_pos.x() - 10, start_pos.y()))
        anim.setKeyValueAt(0.75, QPoint(start_pos.x() + 10, start_pos.y()))
        anim.setKeyValueAt(1, start_pos)
        
        anim.start()
        # Keep reference to avoid GC
        self.shake_anim = anim 

    def flash_screen(self):
        """Red flash effect"""
        self.flash_overlay.show()
        QTimer.singleShot(150, self.flash_overlay.hide)

    def attack(self):
        damage = random.randint(0, self.player.attack)
        self.monster.take_damage(damage)
        self.log_html(f"You attacked for <b style='color:{COLOR_DAMAGE}'>{damage} damage</b>!")
        self.spawn_damage_text(damage, is_player=False)
        self.shake_window() 

        if not self.monster.is_alive():
            self.victory()
            return

        # Process monster status before it can retaliate
        can_act = self._process_monster_status()
        if not self.monster.is_alive():
            self.victory()
            return

        if can_act:
            monster_damage = random.randint(0, self.monster.attack)
            self.player.take_damage(monster_damage)
            self.log_html(f"{self.monster.name} attacks you for <b style='color:{COLOR_DAMAGE}'>{monster_damage} damage</b>!")
            self.spawn_damage_text(monster_damage, is_player=True)
            if monster_damage > 0:
                self.flash_screen()
                self.shake_window()
            
            if not self.player.is_alive():
                self.defeat()
                return
        else:
            self.log_html(f"<i>{self.monster.name} cannot move!</i>")

        self.update_display()

    def use_skill(self):
        if not self.player.skills:
            self.log_html("No skills available!")
            QMessageBox.information(self, "No Skills", "You have no skills to use.")
            return

        dialog = SkillDialog(self.player.skills, parent=self)
        if not dialog.exec_():
            return

        idx = dialog.selected
        if idx is None or idx < 0 or idx >= len(self.player.skills):
            return

        skill = self.player.skills[idx]
        cost = skill.get("mana_cost", skill.get("mana", 0))
        if self.player.mana < cost:
            self.log_html("<span style='color:red'>Not enough mana!</span>")
            return

        # Use skill
        self.player.mana -= cost
        damage = skill.get("damage", 0)
        
        # Apply logic
        self.monster.take_damage(damage)
        skill_name = skill.get('name','skill')
        self.log_html(f"You used <b>{skill_name}</b>! Dealt <b style='color:{COLOR_DAMAGE}'>{damage} damage</b>!")
        self.spawn_damage_text(damage, is_player=False, color="#ffff00") # Yellow for skill crit
        self.shake_window()

        # Apply status effect if present
        effect = skill.get("status_effect") or skill.get("Status_effect") or skill.get("effect")
        duration = skill.get("effect_duration") or skill.get("effectDuration") or skill.get("effect_time") or 0
        if effect:
            self.monster.status_effect = effect
            try:
                self.monster.effect_duration = int(duration)
            except Exception:
                self.monster.effect_duration = 1
            self.log_html(f"{self.monster.name} is now <b style='color:{COLOR_ITEM}'>{effect}</b> for {self.monster.effect_duration} turns!")

        if not self.monster.is_alive():
            self.victory()
            return

        # Monster turn
        can_act = self._process_monster_status()
        if not self.monster.is_alive():
            self.victory()
            return

        if can_act:
            monster_damage = random.randint(0, self.monster.attack)
            self.player.take_damage(monster_damage)
            self.log_html(f"{self.monster.name} attacks for <b style='color:{COLOR_DAMAGE}'>{monster_damage} damage</b>!")
            self.spawn_damage_text(monster_damage, is_player=True)
            if monster_damage > 0:
                self.flash_screen()
                self.shake_window()

            if not self.player.is_alive():
                self.defeat()
                return
        
        self.update_display()

    def use_potion(self):
        if not self.player.potions:
            self.log_html("No potions available!")
            return

        potion_name = list(self.player.potions.keys())[0]
        pinfo = self.shop.potions[potion_name]
        healed = self.player.heal(pinfo.get("heal", 0))
        self.player.potions[potion_name] -= 1
        if self.player.potions[potion_name] == 0:
            del self.player.potions[potion_name]

        self.log_html(f"Used <b>{potion_name}</b>, healed <b style='color:{COLOR_HEAL}'>{healed} HP</b>!")
        FloatingDamage(f"+{healed}", self, QPoint(100, 150), color="#44ff44") # Green for heal

        can_act = self._process_monster_status()
        if not self.monster.is_alive():
            self.victory()
            return

        if can_act:
            monster_damage = random.randint(0, self.monster.attack)
            self.player.take_damage(monster_damage)
            self.log_html(f"{self.monster.name} attacks for <b style='color:{COLOR_DAMAGE}'>{monster_damage} damage</b>!")
            self.spawn_damage_text(monster_damage, is_player=True)
            if monster_damage > 0:
                self.flash_screen()
                self.shake_window()

            if not self.player.is_alive():
                self.defeat()
                return

        self.update_display()

    def flee(self):
        if random.random() < 0.5:
            self.log_html("<b style='color:#ccc'>Successfully fled the battle!</b>")
            QTimer.singleShot(1000, self.close) # Close after 1s
        else:
            self.log_html("<b>Failed to flee!</b>")
            can_act = self._process_monster_status()
            if not self.monster.is_alive():
                self.victory()
                return

            if can_act:
                monster_damage = random.randint(0, self.monster.attack)
                self.player.take_damage(monster_damage)
                self.log_html(f"{self.monster.name} attacks for <b style='color:{COLOR_DAMAGE}'>{monster_damage} damage</b>!")
                self.spawn_damage_text(monster_damage, is_player=True)
                if monster_damage > 0:
                    self.flash_screen()
                    self.shake_window()

                if not self.player.is_alive():
                    self.defeat()
                    return
            
            self.update_display()

    def victory(self):
        xp = random.randint(self.monster.xpmin, self.monster.xpmax)
        gold = random.randint(self.monster.goldmin, self.monster.goldmax)
        self.player.gold += gold
        self.player.earn_xp(xp)
        
        level_up_msg = ""
        xp_needed = self.player.get_xp_for_next_level()
        if self.player.xp >= xp_needed:
            self.player.level_up()
            level_up_msg = f"<br>🎉 <b>LEVEL UP!</b> You are now level {self.player.level}!"
        
        self.player.floor += 1

        self.log_html(f"<br>🏆 <b style='color:{COLOR_GOLD}'>VICTORY!</b><br>Earned {xp} XP and {gold} gold!{level_up_msg}")
        auto_save(self.player)

        QMessageBox.information(self, "Victory", f"Defeated {self.monster.name}!\nEarned {xp} XP and {gold} gold!")
        self.close()

    def defeat(self):
        self.log_html(f"<br>☠️ <b style='color:{COLOR_DAMAGE}'>DEFEATED!</b>")
        QMessageBox.warning(self, "Defeat", f"You were defeated by {self.monster.name}!")
        revive_player(self.player)
        auto_save(self.player)
        self.close()

    def update_display(self):
        self.player_health_bar.setValue(max(0, self.player.health))
        self.monster_health_bar.setValue(max(0, self.monster.health))

    def _process_monster_status(self):
        eff = getattr(self.monster, "status_effect", None)
        dur = getattr(self.monster, "effect_duration", 0)
        if not eff:
            return True

        can_act = True
        try:
            eff = str(eff)
        except:
            pass

        eff_low = eff.lower()

        if eff_low in ("burned", "bleed", "bleeding"):
            dot = random.randint(1, 10)
            self.monster.take_damage(dot)
            self.log_html(f"{self.monster.name} suffers {dot} damage from {eff}!")
            self.spawn_damage_text(dot, is_player=False, color="#ff8800")

        if eff_low in ("stunned", "frozen"):
            can_act = False
            self.log_html(f"{self.monster.name} is {eff} and cannot act!")

        try:
            self.monster.effect_duration = max(0, int(dur) - 1)
        except:
            self.monster.effect_duration = 0

        if self.monster.effect_duration <= 0:
            self.log_html(f"{self.monster.name} is no longer {eff}.")
            self.monster.status_effect = None
        
        return can_act

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.player = None
        self.shop = Shop()
        self.initUI()

    def initUI(self):
        self.setWindowTitle("RPG Game - Dark Fantasy Edition")
        self.resize(1280, 800)
        self.setStyleSheet(DARK_THEME)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)

        left_panel = QFrame()
        left_panel.setFixedWidth(320)
        left_layout = QVBoxLayout(left_panel)
        
        self.stats_panel = StatsPanel()
        left_layout.addWidget(self.stats_panel)
        
        controls_group = QGroupBox("Actions")
        controls_layout = QVBoxLayout()
        
        new_game_btn = QPushButton("New Game")
        new_game_btn.clicked.connect(self.start_new_game)
        controls_layout.addWidget(new_game_btn)
        
        load_btn = QPushButton("Load Game")
        load_btn.clicked.connect(self.load_game_slot)
        controls_layout.addWidget(load_btn)
        
        save_btn = QPushButton("Save Game")
        save_btn.clicked.connect(self.save_game_slot)
        controls_layout.addWidget(save_btn)
        
        controls_group.setLayout(controls_layout)
        left_layout.addWidget(controls_group)
        
        explore_group = QGroupBox("Exploration")
        explore_layout = QVBoxLayout()
        
        forest_btn = QPushButton("🌲 Forest (Easy)")
        forest_btn.clicked.connect(lambda: self.explore("forest"))
        explore_layout.addWidget(forest_btn)
        
        cave_btn = QPushButton("🦇 Cave (Medium)")
        cave_btn.clicked.connect(lambda: self.explore("cave"))
        explore_layout.addWidget(cave_btn)
        
        mountain_btn = QPushButton("🐉 Mountain (Hard)")
        mountain_btn.clicked.connect(lambda: self.explore("mountain"))
        explore_layout.addWidget(mountain_btn)
        
        dungeon_btn = QPushButton("🏰 Dungeon Boss")
        dungeon_btn.setStyleSheet("background-color: #d32f2f; color: white;")
        dungeon_btn.clicked.connect(self.dungeon_battle)
        explore_layout.addWidget(dungeon_btn)
        
        explore_group.setLayout(explore_layout)
        left_layout.addWidget(explore_group)
        
        left_layout.addStretch()
        main_layout.addWidget(left_panel)

        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        self.tabs = QTabWidget()
        
        self.messages = QTextEdit()
        self.messages.setReadOnly(True)
        self.tabs.addTab(self.messages, "Adventure Log")
        
        self.inventory_panel = InventoryPanel(self.shop)
        self.tabs.addTab(self.inventory_panel, "Inventory")
        
        self.shop_panel = ShopPanel(self.shop)
        self.tabs.addTab(self.shop_panel, "Shop")
        
        self.crafting_panel = self.create_crafting_panel()
        self.tabs.addTab(self.crafting_panel, "Crafting")
        
        right_layout.addWidget(self.tabs)
        main_layout.addWidget(right_panel)

    def start_new_game(self):
        dialog = CharacterCreationDialog(self)
        if dialog.exec_():
            self.player = dialog.player
            self.shop_panel.player = self.player
            self.stats_panel.update_stats(self.player)
            self.inventory_panel.update_inventory(self.player)
            self.log_html(f"Welcome, <b>{self.player.name}</b> the {self.player.klass}!")
            auto_save(self.player)

    def load_game_slot(self):
        player = load_game()
        if player:
            self.player = player
            self.shop_panel.player = self.player
            self.stats_panel.update_stats(self.player)
            self.inventory_panel.update_inventory(self.player)
            self.log_html(f"Welcome back, <b>{self.player.name}</b>!")
        else:
            QMessageBox.warning(self, "Error", "No save file found!")

    def save_game_slot(self):
        if self.player:
            save_game(self.player)
            self.log_html("Game saved.")
            QMessageBox.information(self, "Success", "Game saved successfully!")
        else:
            QMessageBox.warning(self, "Error", "No character to save!")

    def log_html(self, html):
        self.messages.append(html)
        sb = self.messages.verticalScrollBar()
        sb.setValue(sb.maximum())

    def update_display(self):
        if self.player:
            self.stats_panel.update_stats(self.player)
            self.inventory_panel.update_inventory(self.player)

    def explore(self, location):
        if not self.player:
            QMessageBox.warning(self, "Error", "Create a character first!")
            return
            
        self.log_html(f"<br>Exploring <b>{location}</b>...")
        
        if random.random() < 0.3:
            self.log_html("Found nothing of interest.")
        elif random.random() < 0.6:
            monster = get_monster_for_floor(self.player.floor)
            self.log_html(f"Encountered a <b style='color:{COLOR_MONSTER}'>{monster.name}</b>!")
            battle_window = BattleWindow(self.player, monster, self.shop, self)
            battle_window.exec_()
            self.update_display()
            auto_save(self.player)
        else:
            gold = random.randint(10, 50)
            self.player.gold += gold
            self.log_html(f"Found <span style='color:{COLOR_GOLD}'>{gold} gold</span>!")
            if random.random() < 0.3:
                mat = "Herb" if location == "forest" else "Iron Ore" if location == "cave" else "Magic Stone"
                self.player.materials[mat] = self.player.materials.get(mat, 0) + 1
                self.log_html(f"Found material: <span style='color:{COLOR_ITEM}'>{mat}</span>")
            self.update_display()
            auto_save(self.player)

    def dungeon_battle(self):
        if not self.player:
            QMessageBox.warning(self, "Error", "No player loaded!")
            return

        monster = get_monster_for_floor(self.player.floor)
        self.log_html(f"<br>🏰 Entered Dungeon Floor {self.player.floor}. <b style='color:{COLOR_MONSTER}'>{monster.name}</b> is guarding the room!")

        battle_window = BattleWindow(self.player, monster, self.shop, self)
        battle_window.exec_()

        auto_save(self.player)
        self.update_display()

    def create_crafting_panel(self):
        panel = QWidget()
        layout = QVBoxLayout()
        title = QLabel("Crafting Workshop")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        layout.addWidget(title)
        self.crafting_recipes_list = QListWidget()
        layout.addWidget(self.crafting_recipes_list)
        craft_btn = QPushButton("🛠️ Craft Selected Item")
        craft_btn.setStyleSheet("background-color: #e65100; color: white;")
        craft_btn.clicked.connect(self.craft_item)
        layout.addWidget(craft_btn)
        self.crafting_info = QLabel("<i>Select a recipe above to see requirements.</i>")
        layout.addWidget(self.crafting_info)
        panel.setLayout(layout)
        self.refresh_crafting_recipes()
        return panel

    def refresh_crafting_recipes(self):
        self.crafting_recipes_list.clear()
        for recipe_name, recipe_data in sorted(CRAFTING_RECIPES.items()):
            ingredients = recipe_data.get("ingredients", {})
            ingredients_text = ", ".join([f"{item} x{qty}" for item, qty in ingredients.items()])
            item_text = f"{recipe_name} | Requires: {ingredients_text}"
            self.crafting_recipes_list.addItem(item_text)

    def craft_item(self):
        if not self.player:
            QMessageBox.warning(self, "Error", "No player loaded!")
            return

        current_item = self.crafting_recipes_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "Error", "Please select a recipe!")
            return

        recipe_name = current_item.text().split(" | ")[0]
        if recipe_name not in CRAFTING_RECIPES:
            recipe_name = current_item.text().split(" - ")[0]
        
        if recipe_name not in CRAFTING_RECIPES:
             QMessageBox.warning(self, "Error", "Recipe not found!")
             return

        recipe = CRAFTING_RECIPES[recipe_name]
        ingredients = recipe.get("ingredients", {})

        for material, required_qty in ingredients.items():
            available_qty = self.player.materials.get(material, 0)
            if available_qty < required_qty:
                QMessageBox.warning(self, "Not Enough Materials", f"Need {required_qty} {material}(s), but you only have {available_qty}.")
                return

        for material, required_qty in ingredients.items():
            self.player.materials[material] -= required_qty
            if self.player.materials[material] == 0:
                del self.player.materials[material]

        self.player.inventory.append(recipe_name)
        QMessageBox.information(self, "Success", f"Successfully crafted {recipe_name}!")
        self.log_html(f"🛠️ Crafted <b style='color:{COLOR_GOLD}'>{recipe_name}</b>!")
        auto_save(self.player)
        self.update_display()
        self.refresh_crafting_recipes()

def main():
    app = QApplication(sys.argv)
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()
