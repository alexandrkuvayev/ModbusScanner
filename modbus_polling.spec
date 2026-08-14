# -*- mode: python ; coding: utf-8 -*-
"""Сборка Modbus Polling в один exe-файл.

Запуск:  pyinstaller modbus_polling.spec --noconfirm
Результат: dist/ModbusPolling.exe
"""

from PyInstaller.utils.hooks import collect_submodules

# pymodbus часть модулей подгружает динамически — забираем пакет целиком
hidden = collect_submodules("pymodbus")
# numpy 2.x раскладывает C-расширения по numpy._core.*; штатный hook старее
# установленной версии numpy и часть модулей пропускает, поэтому собираем сами
hidden += collect_submodules("numpy")
# pyqtgraph подгружает бэкенды и функции отрисовки динамически
hidden += collect_submodules("pyqtgraph")
# перечисление COM-портов на Windows
hidden += [
    "serial.tools.list_ports",
    "serial.tools.list_ports_windows",
]

# Тяжёлые модули Qt, которые приложению не нужны.
# Без них exe меньше примерно вдвое.
excludes = [
    "PySide6.QtWebEngineCore",
    "PySide6.QtWebEngineWidgets",
    "PySide6.QtWebEngineQuick",
    "PySide6.QtWebChannel",
    "PySide6.QtWebSockets",
    "PySide6.QtQuick",
    "PySide6.QtQuick3D",
    "PySide6.QtQuickWidgets",
    "PySide6.QtQml",
    "PySide6.Qt3DCore",
    "PySide6.Qt3DRender",
    "PySide6.Qt3DInput",
    "PySide6.Qt3DLogic",
    "PySide6.Qt3DAnimation",
    "PySide6.Qt3DExtras",
    "PySide6.QtMultimedia",
    "PySide6.QtMultimediaWidgets",
    "PySide6.QtCharts",
    "PySide6.QtDataVisualization",
    "PySide6.QtPdf",
    "PySide6.QtPdfWidgets",
    "PySide6.QtBluetooth",
    "PySide6.QtNfc",
    "PySide6.QtPositioning",
    "PySide6.QtLocation",
    "PySide6.QtRemoteObjects",
    "PySide6.QtScxml",
    "PySide6.QtSensors",
    "PySide6.QtSerialBus",
    "PySide6.QtSpatialAudio",
    "PySide6.QtTest",
    "PySide6.QtDesigner",
    "PySide6.QtHelp",
    "PySide6.QtUiTools",
    "PySide6.QtSql",
    # прочее ненужное
    "tkinter",
    "matplotlib",
    "scipy",
    "pandas",
    "PyQt5",
    "PyQt6",
]

a = Analysis(
    ["main.py"],
    pathex=[],
    binaries=[],
    # руководство и иконка — вкладываются в exe и читаются из _MEIPASS
    datas=[("MANUAL.md", "."), ("icon.png", ".")],
    hiddenimports=hidden,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="ModbusPolling",
    icon="icon.ico",          # иконка в заголовке, панели задач и Проводнике
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,          # оконное приложение, без консоли
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
