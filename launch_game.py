#!/usr/bin/env python3
"""
RPG Game - Quick Setup & Launcher Script
Jalankan script ini untuk setup otomatis dan launch game
"""

import subprocess
import sys
import os

def main():
    print("\n" + "="*70)
    print("  🎮 RPG Game - PyQt5 Desktop Application 🎮")
    print("  Setup & Launcher Script")
    print("="*70 + "\n")

    # Check Python version
    if sys.version_info < (3, 7):
        print("❌ Diperlukan Python 3.7+!")
        sys.exit(1)

    print("✓ Versi Python OK:", sys.version.split()[0])

    # Check if PyQt5 is installed
    print("\n📦 Memeriksa dependensi...")
    try:
        import PyQt5
        print("✓ PyQt5 sudah terinstal")
    except ImportError:
        print("⚠️  PyQt5 tidak ditemukan. Menginstall...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "PyQt5", "-q"])
        print("✓ PyQt5 berhasil diinstal!")

    # Check if contoh.py exists
    if not os.path.exists("contoh.py"):
        print("❌ Error: contoh.py tidak ditemukan!")
        print("Pastikan contoh.py ada di folder yang sama dengan script ini.")
        sys.exit(1)
    print("✓ contoh.py ditemukan")

    # Check if game_gui.py exists
    if not os.path.exists("game_gui.py"):
        print("❌ Error: game_gui.py tidak ditemukan!")
        sys.exit(1)
    print("✓ game_gui.py ditemukan")

    print("\n" + "="*70)
    print("✓ Semua pemeriksaan berhasil! Menjalankan game...")
    print("="*70 + "\n")

    # Launch the game
    try:
        subprocess.call([sys.executable, "game_gui.py"])
    except Exception as e:
        print(f"❌ Gagal menjalankan game: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
