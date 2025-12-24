# RPG Game - PyQt5 Desktop Edition

Aplikasi desktop RPG yang dibuat dengan Python dan PyQt5. Game ini adalah versi GUI dari script console original dengan semua fitur gameplay yang sama.

## 🎮 Fitur

- ✅ **Character Creation**: Buat karakter dengan 3 kelas berbeda (Warrior, Mage, Archer)
- ✅ **Exploration**: Jelajahi Forest, Cave, dan Mountain untuk mencari items dan gold
- ✅ **Dungeon Battles**: Battle melawan monster di dungeon dengan mekanisme turn-based
- ✅ **Inventory System**: Manage items, potions, materials, dan equipment
- ✅ **Crafting System**: Craft item baru dari materials yang dikumpulkan
- ✅ **Shop**: Belanja equipment dan potions di town
- ✅ **Save/Load**: Simpan dan load progress game
- ✅ **Real-time Stats**: Monitor health, mana, XP, dan level character

## 📋 Requirements

- Python 3.7+
- PyQt5
- Windows, macOS, atau Linux

## 🚀 Cara Menjalankan

### Opsi 1: Run dengan Python (Recommended untuk development)

1. Buka Command Prompt / PowerShell
2. Navigate ke folder project:
   ```
   cd c:\xampp\htdocs\project
   ```

3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

4. Jalankan aplikasi:
   ```
   python game_gui.py
   ```

### Opsi 2: Double-click run_game.bat (Windows)

Cukup double-click file `run_game.bat` untuk menjalankan aplikasi. Script ini akan otomatis install PyQt5 jika belum ada.

### Opsi 3: Build Executable Standalone

Buat aplikasi standalone yang tidak perlu Python:

```
pip install cx_Freeze
python build_exe.py build
```

File executable akan ada di folder `dist/RPGGame.exe`

## 🎯 Cara Bermain

### 1. **Membuat Karakter**
- Klik "New Game"
- Masukkan nama karakter
- Pilih kelas: Warrior (HP tinggi), Mage (ATK tinggi), atau Archer (balanced)
- Klik "Create"

### 2. **Exploration**
- Klik tombol explore (Forest, Cave, atau Mountain)
- Setiap kali explore ada 4 kemungkinan:
  - Menemukan item (ditambah ke materials)
  - Menemukan gold
  - Bertemu monster → Battle
  - Jatuh ke trap → Ambil damage

### 3. **Battle**
Dalam battle turn-based:
- **Attack**: Damage random 0-ATK
- **Skill**: Gunakan class-specific skill (butuh mana)
- **Potion**: Heal atau restore mana
- **Flee**: Coba kabur (50% chance)

### 4. **Town**
- **Shop**: Beli equipment dan potions
- **Inn**: Heal full HP/Mana untuk 30 gold

### 5. **Inventory**
- **Items**: Equipment yang bisa dipakai
- **Potions**: Consumable untuk healing/mana
- **Materials**: Bahan crafting
- **Equipment**: Slot equipment yang sedang dipakai

### 6. **Crafting**
- Collect materials dari exploration
- Buka Crafting tab
- Pilih recipe dan craft jika materials cukup

### 7. **Dungeon**
- Harder battles dengan monster lebih kuat
- Floor semakin tinggi = monster semakin kuat
- Loot yang lebih baik dari exploration

## 💾 Save System

Game otomatis di-save setiap kali:
- Selesai battle
- Exploration
- Belanja
- Crafting

Manual save juga bisa dengan klik tombol "Save Game".

Save file: `savegame.json` (di folder yang sama dengan script)

## 🛠️ Troubleshooting

### Error: "No module named PyQt5"
```
pip install PyQt5
```

### Error saat membuka game
Pastikan file `contoh.py` ada di folder yang sama dengan `game_gui.py`

### Game tidak bisa di-save
Pastikan folder project memiliki write permission

### Battle window tidak muncul
Coba tutup semua PyQt5 window dan buka kembali aplikasi

## 📁 File Structure

```
project/
├── contoh.py           # Original game logic
├── game_gui.py         # GUI application
├── build_exe.py        # Packaging script
├── requirements.txt    # Python dependencies
├── run_game.bat        # Quick launcher (Windows)
├── savegame.json       # Game save file (auto-created)
└── README.md           # This file
```

## 🔧 Development

Untuk modify atau extend aplikasi:

1. Edit `contoh.py` untuk mengubah game logic
2. Edit `game_gui.py` untuk mengubah UI
3. Restart aplikasi untuk melihat perubahan

## 📝 Catatan

- Original script: `contoh.py` (text-based)
- GUI version: `game_gui.py` (PyQt5)
- Semua game logic tetap sama, hanya UI yang berbeda

## 🎓 Learning Resources

- PyQt5: https://doc.qt.io/qtforpython/
- Game Development: https://www.pygame.org/
- Python: https://www.python.org/

---

**Version**: 1.0  
**Created**: 2025  
**Status**: Production Ready ✅
