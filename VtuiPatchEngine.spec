# -*- mode: python ; coding: utf-8 -*-
# 供 Inno Setup 调用的命令行引擎（无界面）

from PyInstaller.utils.hooks import collect_dynamic_libs

a = Analysis(
    ['src/vtp_cli.py'],
    pathex=['src'],
    binaries=collect_dynamic_libs('keystone'),
    datas=[],
    hiddenimports=[],
    hookspath=[],
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='VtuiPatchEngine',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    version='version_info.txt',
)
