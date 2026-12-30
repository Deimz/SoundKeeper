# -*- mode: python ; coding: utf-8 -*-


import sys

# Use "SoundKeeper.spec -- --onedir" for a single resident process.
folder = "--onedir" in sys.argv

a = Analysis(
    ['soundkeeper.py'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['numpy'],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    *([] if folder else [a.binaries, a.datas]),
    [],
    name='SoundKeeper',
    exclude_binaries=folder,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    manifest='SoundKeeper.manifest',
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['icon.ico'],
)

if folder:
    bundle = COLLECT(exe, a.binaries, a.datas, name='SoundKeeper', upx=False)
