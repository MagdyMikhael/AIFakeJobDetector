# -*- mode: python ; coding: utf-8 -*-

from PyInstaller.utils.hooks import collect_all

# ======================================================
# COLLECT PACKAGES
# ======================================================

packages = [
    'easyocr',
    'torch',
    'torchvision',
    'transformers',
    'sentence_transformers',
    'cv2'
]

binaries = []
datas = []
hiddenimports = []

for package in packages:

    tmp = collect_all(package)

    datas += tmp[0]
    binaries += tmp[1]
    hiddenimports += tmp[2]

# ======================================================
# EXTRA TORCH IMPORTS
# ======================================================

hiddenimports += [
    'torch',
    'torchvision',
    'torch._dynamo',
    'torch._dynamo.polyfills',
    'torch._dynamo.polyfills.copy',
    'torch._dynamo.polyfills.builtins',
    'sentence_transformers',
    'transformers',
    'cv2',
    'easyocr'
]

# ======================================================
# ANALYSIS
# ======================================================

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=['runtime_hook.py'],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

# ======================================================
# EXECUTABLE
# ======================================================

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='JobShieldAI',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
)