# -*- coding: utf-8 -*-
"""安装/还原流程：校验、备份、写入、日志。"""

from __future__ import annotations

import csv
import io
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from . import patcher
from .i18n import tr

EXE_NAME = "VectorThrust.exe"
BACKUP_NAME = "VectorThrust.exe.vtui.bak"
LOG_DIR = Path(os.environ.get("LOCALAPPDATA") or tempfile.gettempdir()) / "VtuiPatch"
LOG_FILE = LOG_DIR / "patch.log"


class InstallError(RuntimeError):
    """安装/还原过程中的可预期错误；code 供安装器外壳判断。"""

    def __init__(self, message: str, code: int = 1):
        super().__init__(message)
        self.code = code


class Logger:
    """同时写入日志文件和回调（用于 GUI 显示）。"""

    def __init__(self, callback=None):
        self.callback = callback
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        self._fh = open(LOG_FILE, "a", encoding="utf-8")

    def __call__(self, message: str) -> None:
        line = "[%s] %s" % (time.strftime("%Y-%m-%d %H:%M:%S"), message)
        try:
            self._fh.write(line + "\n")
            self._fh.flush()
        except OSError:
            pass
        if self.callback:
            self.callback(message)

    def close(self) -> None:
        try:
            self._fh.close()
        except OSError:
            pass


def _game_pids() -> set[int]:
    try:
        out = subprocess.run(
            ["tasklist", "/FI", "IMAGENAME eq " + EXE_NAME, "/FO", "CSV", "/NH"],
            capture_output=True, text=True, errors="ignore", timeout=10,
        ).stdout
    except Exception:
        return set()
    pids: set[int] = set()
    for row in csv.reader(io.StringIO(out)):
        if len(row) >= 2 and row[0].strip().lower() == EXE_NAME.lower():
            try:
                pids.add(int(row[1]))
            except ValueError:
                pass
    return pids


def is_game_running() -> bool:
    """游戏是否有可见窗口。用窗口枚举判断，避免受 tasklist 本地化文案影响，
    也不会把崩溃残留的无窗口进程当成“正在运行”。"""
    pids = _game_pids()
    if not pids:
        return False
    try:
        import ctypes
        from ctypes import wintypes

        user32 = ctypes.windll.user32
        state = {"visible": False}
        proc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

        def callback(hwnd, _lparam):
            pid = wintypes.DWORD()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            if pid.value in pids and user32.IsWindowVisible(hwnd):
                state["visible"] = True
                return False
            return True

        user32.EnumWindows(proc(callback), 0)
        return state["visible"]
    except Exception:
        return True  # 无法判断时保守处理


def find_backup(game_dir: Path) -> Path | None:
    p = Path(game_dir) / BACKUP_NAME
    return p if p.exists() else None


def check(game_dir: Path) -> dict:
    exe = Path(game_dir) / EXE_NAME
    if not exe.exists():
        raise InstallError(tr("err_no_exe", name=EXE_NAME, path=game_dir), 26)
    data = exe.read_bytes()
    info = patcher.inspect(data)
    bak = find_backup(game_dir)
    info.update({
        "exe": str(exe),
        "backup": str(bak) if bak else None,
        "backup_valid": bool(bak and patcher.sha256(bak.read_bytes())
                             == patcher.ORIGINAL_SHA256),
    })
    return info


def _atomic_write(path: Path, data: bytes) -> None:
    tmp = path.with_name(path.name + ".new")
    try:
        tmp.write_bytes(data)
        os.replace(tmp, path)
    finally:
        if tmp.exists():
            try:
                tmp.unlink()
            except OSError:
                pass


def install(game_dir: Path, log: Logger, allow_unknown: bool = False) -> dict:
    game_dir = Path(game_dir)
    exe = game_dir / EXE_NAME
    bak = game_dir / BACKUP_NAME

    if is_game_running():
        raise InstallError(tr("err_game_running"), 20)

    log(tr("checking_target", path=exe))
    info = check(game_dir)
    if info["status"] == "patched":
        raise InstallError(tr("err_already_patched"), 21)
    if info["status"] == "invalid":
        raise InstallError(tr("err_invalid_exe"), 13)
    if info["status"] == "unknown" and not allow_unknown:
        raise InstallError(
            tr("err_unknown_version",
               actual=info["sha256"], expected=patcher.ORIGINAL_SHA256), 22
        )

    # 备份
    if bak.exists():
        if patcher.sha256(bak.read_bytes()) != patcher.ORIGINAL_SHA256:
            raise InstallError(tr("err_backup_not_original", name=BACKUP_NAME), 27)
        log(tr("log_backup_existing", path=bak))
    else:
        log(tr("log_backup", path=bak))
        shutil.copy2(exe, bak)

    log(tr("log_building"))
    patched = patcher.build_patch(exe.read_bytes(), allow_unknown=allow_unknown)

    log(tr("log_writing"))
    try:
        _atomic_write(exe, patched)
    except PermissionError as exc:
        raise InstallError(tr("err_permission", err=exc), 25)

    log(tr("log_verifying"))
    result = patcher.inspect(exe.read_bytes())
    if result["status"] != "patched":
        raise InstallError(tr("err_verify_failed"))
    log(tr("log_done", sha=result["sha256"]))
    return {"status": "patched", "sha256": result["sha256"], "backup": str(bak)}


def restore(game_dir: Path, log: Logger) -> dict:
    game_dir = Path(game_dir)
    exe = game_dir / EXE_NAME
    bak = game_dir / BACKUP_NAME

    if is_game_running():
        raise InstallError(tr("err_restore_running"), 20)
    if not bak.exists():
        raise InstallError(tr("err_no_backup", path=bak), 23)
    data = bak.read_bytes()
    if patcher.sha256(data) != patcher.ORIGINAL_SHA256:
        raise InstallError(tr("err_backup_invalid"), 24)

    log(tr("log_restoring", src=bak, dst=exe))
    try:
        _atomic_write(exe, data)
    except PermissionError as exc:
        raise InstallError(tr("err_permission", err=exc), 25)
    log(tr("log_restore_done", sha=patcher.sha256(exe.read_bytes())))
    return {"status": "original", "sha256": patcher.sha256(data)}
