# -*- coding: utf-8 -*-
"""通过 Steam 注册表与 libraryfolders.vdf 定位游戏目录。"""

from __future__ import annotations

import os
import re
from pathlib import Path

GAME_FOLDER = "VectorThrust"


def _steam_root() -> Path | None:
    try:
        import winreg
    except ImportError:
        return None

    candidates = []
    for hive, key in (
        (winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam"),
    ):
        try:
            with winreg.OpenKey(hive, key) as k:
                for name in ("SteamPath", "InstallPath"):
                    try:
                        candidates.append(Path(winreg.QueryValueEx(k, name)[0]))
                    except OSError:
                        pass
        except OSError:
            pass
    for c in candidates:
        if (c / "steamapps").exists():
            return c
    return None


def _library_paths(root: Path) -> list[Path]:
    paths = [root]
    vdf = root / "steamapps" / "libraryfolders.vdf"
    if vdf.exists():
        try:
            text = vdf.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            text = ""
        for m in re.finditer(r'"path"\s+"([^"]+)"', text):
            p = Path(m.group(1).replace("\\\\", "\\"))
            if p not in paths:
                paths.append(p)
    return paths


def find_game_dirs() -> list[Path]:
    """返回可能的游戏安装目录（去重、仅保留存在 EXE 的目录）。"""
    found: list[Path] = []
    root = _steam_root()
    if root:
        for lib in _library_paths(root):
            d = lib / "steamapps" / "common" / GAME_FOLDER
            if (d / "VectorThrust.exe").exists() and d not in found:
                found.append(d)

    # 安装器自身所在目录（方便手动放到游戏目录运行）
    here = Path(os.path.abspath("."))
    for d in (here, here.parent):
        if (d / "VectorThrust.exe").exists() and d not in found:
            found.append(d)

    # 常见默认路径
    for env in ("ProgramFiles(x86)", "ProgramFiles"):
        base = os.environ.get(env)
        if base:
            d = Path(base) / "Steam" / "steamapps" / "common" / GAME_FOLDER
            if (d / "VectorThrust.exe").exists() and d not in found:
                found.append(d)
    return found
