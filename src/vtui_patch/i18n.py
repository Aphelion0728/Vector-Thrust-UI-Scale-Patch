# -*- coding: utf-8 -*-
"""极简双语支持（中文 / 英文），供安装向导与安装流程共用。"""

from __future__ import annotations

STRINGS = {
    "zh": {
        "app_title": "VectorThrust UI 缩放补丁安装向导",
        "version": "0.8.0（补丁 v11）",
        "language": "语言：",
        "step": "第 {n}/{total} 步 · {title}",
        "step_welcome": "欢迎",
        "step_dir": "选择游戏目录",
        "step_action": "安装 / 还原",
        "step_done": "完成",
        "welcome_text": (
            "本向导会为 VectorThrust 安装“UI 720p 逻辑缩放”补丁，\n"
            "让高分屏下界面与鼠标命中保持一致，且 HUD 投影正确。\n\n"
            "• 仅支持 Steam 版原版 VectorThrust.exe\n"
            "• 安装前会自动备份为 VectorThrust.exe.vtui.bak\n"
            "• 可随时使用“还原原版”恢复\n"
            "• 打补丁/还原时请先退出游戏\n\n"
            "支持的原版 SHA256：\n{hash}"
        ),
        "dir_prompt": "游戏安装目录（包含 VectorThrust.exe）：",
        "browse": "浏览…",
        "autodetect": "自动检测",
        "status_no_dir": "请选择游戏目录",
        "status_read_error": "无法读取：{err}",
        "status_original": "检测到受支持的原版，可安装补丁。",
        "status_patched": "已安装补丁。如需恢复请使用“还原原版”。",
        "status_unknown": "版本不受支持（SHA256 不符）。",
        "status_invalid": "不是有效的可执行文件。",
        "status_sha": "SHA256：{sha}",
        "status_backup": "备份：{path}（{state}）",
        "state_valid": "有效",
        "state_invalid": "无效！",
        "action_hint": "请选择要执行的操作。安装补丁前会自动校验版本并备份原文件。",
        "btn_install": "安装补丁",
        "btn_restore": "还原原版",
        "btn_back": "上一步",
        "btn_next": "下一步",
        "btn_start": "开始执行",
        "btn_close": "关闭",
        "warn_no_dir": "请先选择游戏目录。",
        "processing": "正在处理，请稍候…",
        "done_install": (
            "安装成功。请启动游戏验证：\n"
            "• 菜单悬浮与点击位置一致\n"
            "• HUD 速度/高度/航向与锁定框正常"
        ),
        "done_restore": "已还原为原版。",
        "done_failed": "操作失败：\n{err}",
        "log_start_patch": "—— 开始：安装补丁 ——",
        "log_start_restore": "—— 开始：还原原版 ——",
        # installer
        "checking_target": "检查目标文件：{path}",
        "err_no_exe": "目录中找不到 {name}：{path}",
        "err_game_running": "游戏正在运行，请先退出 VectorThrust 再打补丁。",
        "err_restore_running": "游戏正在运行，请先退出 VectorThrust 再还原。",
        "err_already_patched": "该游戏已经安装过补丁。如需重装，请先点击“还原原版”。",
        "err_invalid_exe": "目标文件不是有效的 Windows 可执行文件。",
        "err_unknown_version": (
            "不是受支持的原版版本（SHA256 不符）。\n当前：{actual}\n支持：{expected}"
        ),
        "log_backup_existing": "沿用已有原版备份：{path}",
        "log_backup": "备份原版到：{path}",
        "err_backup_not_original": "已存在备份 {name}，但内容不是原版，已中止以免覆盖。",
        "log_building": "生成补丁数据（内嵌汇编桩）…",
        "log_writing": "写入补丁…",
        "err_permission": "写入被拒绝（权限不足），请以管理员身份运行。\n{err}",
        "log_verifying": "校验结果…",
        "err_verify_failed": "补丁写入后校验失败，请用备份还原后重试。",
        "log_done": "完成。补丁后 SHA256：{sha}",
        "err_no_backup": "找不到原版备份：{path}",
        "err_backup_invalid": "备份校验失败（不是受支持的原版），已中止。",
        "log_restoring": "从备份还原：{src} -> {dst}",
        "log_restore_done": "还原完成。SHA256：{sha}",
    },
    "en": {
        "app_title": "VectorThrust UI Scaling Patch Setup",
        "version": "0.8.0 (patch v11)",
        "language": "Language:",
        "step": "Step {n} of {total} · {title}",
        "step_welcome": "Welcome",
        "step_dir": "Select game folder",
        "step_action": "Install / Restore",
        "step_done": "Done",
        "welcome_text": (
            "This wizard installs the \"UI 720p logical scaling\" patch for "
            "VectorThrust,\nso that menus and mouse hit-testing stay aligned on "
            "high-DPI displays and the HUD projects correctly.\n\n"
            "• Only the original Steam VectorThrust.exe is supported\n"
            "• The original file is backed up as VectorThrust.exe.vtui.bak\n"
            "• You can restore the original at any time\n"
            "• Please close the game before patching or restoring\n\n"
            "Supported original SHA256:\n{hash}"
        ),
        "dir_prompt": "Game folder (containing VectorThrust.exe):",
        "browse": "Browse…",
        "autodetect": "Auto-detect",
        "status_no_dir": "Please select the game folder",
        "status_read_error": "Cannot read: {err}",
        "status_original": "Supported original detected. Ready to patch.",
        "status_patched": "Patch already installed. Use \"Restore original\" to revert.",
        "status_unknown": "Unsupported version (SHA256 mismatch).",
        "status_invalid": "Not a valid executable.",
        "status_sha": "SHA256: {sha}",
        "status_backup": "Backup: {path} ({state})",
        "state_valid": "valid",
        "state_invalid": "invalid!",
        "action_hint": (
            "Choose an action. The version is verified and the original file is "
            "backed up before patching."
        ),
        "btn_install": "Install patch",
        "btn_restore": "Restore original",
        "btn_back": "Back",
        "btn_next": "Next",
        "btn_start": "Start",
        "btn_close": "Close",
        "warn_no_dir": "Please select the game folder first.",
        "processing": "Working, please wait…",
        "done_install": (
            "Patch installed. Start the game and verify:\n"
            "• menu hover matches the cursor\n"
            "• HUD speed/altitude/heading and target box look correct"
        ),
        "done_restore": "Restored to the original executable.",
        "done_failed": "Failed:\n{err}",
        "log_start_patch": "--- Start: install patch ---",
        "log_start_restore": "--- Start: restore original ---",
        # installer
        "checking_target": "Checking target: {path}",
        "err_no_exe": "Cannot find {name} in: {path}",
        "err_game_running": "The game is running. Close VectorThrust before patching.",
        "err_restore_running": "The game is running. Close VectorThrust before restoring.",
        "err_already_patched": (
            "The patch is already installed. Use \"Restore original\" to reinstall."
        ),
        "err_invalid_exe": "The target file is not a valid Windows executable.",
        "err_unknown_version": (
            "Unsupported original version (SHA256 mismatch).\n"
            "Current: {actual}\nExpected: {expected}"
        ),
        "log_backup_existing": "Using existing original backup: {path}",
        "log_backup": "Backing up original to: {path}",
        "err_backup_not_original": (
            "Backup {name} exists but is not the original; aborted to avoid overwriting it."
        ),
        "log_building": "Building patch data (assembling stubs)…",
        "log_writing": "Writing patch…",
        "err_permission": (
            "Write denied (insufficient permissions). "
            "Please run as administrator.\n{err}"
        ),
        "log_verifying": "Verifying result…",
        "err_verify_failed": (
            "Verification failed after writing. Restore from the backup and retry."
        ),
        "log_done": "Done. Patched SHA256: {sha}",
        "err_no_backup": "Original backup not found: {path}",
        "err_backup_invalid": "Backup validation failed (not a supported original). Aborted.",
        "log_restoring": "Restoring from backup: {src} -> {dst}",
        "log_restore_done": "Restore complete. SHA256: {sha}",
    },
}

_current = "zh"


def set_language(lang: str) -> None:
    global _current
    _current = lang if lang in STRINGS else "zh"


def get_language() -> str:
    return _current


def tr(key: str, **kwargs) -> str:
    text = STRINGS.get(_current, STRINGS["zh"]).get(key)
    if text is None:
        text = STRINGS["zh"].get(key, key)
    return text.format(**kwargs) if kwargs else text


def detect_system_language() -> str:
    """根据 Windows 界面语言返回 zh 或 en（默认 en）。"""
    try:
        import ctypes

        langid = ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF
        if langid == 0x04:  # 中文（简/繁）
            return "zh"
        return "en"
    except Exception:
        return "zh"
