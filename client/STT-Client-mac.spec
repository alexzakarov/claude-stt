# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec file for macOS STT Client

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
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

# Optional: Create .app bundle (uncomment if you want a .app instead of standalone executable)
# app = BUNDLE(
#     exe,
#     name='STT-Client.app',
#     icon=None,
#     bundle_identifier='com.stt.client',
#     info_plist={
#         'CFBundleName': 'STT Client',
#         'CFBundleDisplayName': 'STT Client',
#         'CFBundleVersion': '1.0.0',
#         'CFBundleShortVersionString': '1.0.0',
#         'NSMicrophoneUsageDescription': 'This app needs access to your microphone to record audio for transcription.',
#         'NSAppleEventsUsageDescription': 'This app needs to control keyboard events for automation.',
#     },
# )
