# -*- mode: python ; coding: utf-8 -*-

# Minimal PyInstaller spec file for STT Client
# Excludes unnecessary large packages like TensorFlow, Torch, etc.

block_cipher = None

# Packages to exclude to reduce size
excludes = [
    'tensorflow',
    'torch',
    'torchvision',
    'torchaudio',
    'transformers',
    'pandas',
    'matplotlib',
    'IPython',
    'jupyter',
    'notebook',
    'pytest',
    'sklearn',
    'cv2',
    'PIL',
    'tkinter',
    'wx',
    'PyQt5',
    'PyQt6',
]

a = Analysis(
    ['client.py'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=[
        'numpy.core._methods',
        'numpy.lib.format',
        'scipy.signal',
        'scipy.special._ufuncs_cxx',
        'sounddevice',
        'websockets',
        'keyboard',
        'pyautogui',
        'pyperclip',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='STT-Client',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
