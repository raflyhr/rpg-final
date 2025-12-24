"""
Setup script untuk packaging aplikasi menjadi executable Windows standalone.
Jalankan: python build_exe.py

Ini akan membuat folder 'dist' dengan executable yang bisa langsung dijalankan
tanpa perlu Python atau dependency lain.
"""

from cx_Freeze import setup, Executable
from sys import version_info, version, executable, exit

# Platform-specific setup
include_files = [
    ('contoh.py', 'contoh.py'),
    ('savegame.json', 'savegame.json'),
    ('requirements.txt', 'requirements.txt'),
]

includes = [
    'PyQt5.QtCore',
    'PyQt5.QtGui',
    'PyQt5.QtWidgets',

]

excludes = [
    'tkinter',
    'matplotlib',
    'numpy',
    'pandas',
]

build_exe_options = {
    'packages': includes,
    'excludes': excludes,
    'include_files': include_files,
}

# Exe setup
executables = [
    Executable(
        script='game_gui.py',
        base='gui',
        target_name='RPGGame.exe',
        icon=None,
    )
]

setup(
    name='RPG Game',
    version='1.0',
    description='RPG Game - PyQt5 Edition',
    options={'build_exe': build_exe_options},
    executables=executables
)
