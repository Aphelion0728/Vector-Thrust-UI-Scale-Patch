# -*- coding: utf-8 -*-
"""命令行入口：python -m vtui_patch.cli --game-dir ... --patch|--restore|--check"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import installer, patcher, steam
from .i18n import set_language

# --check 的返回码（供安装器外壳识别）
CHECK_CODES = {"original": 10, "patched": 11, "unknown": 12, "invalid": 13}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description="VectorThrust UI 720p 逻辑缩放补丁（命令行版）"
    )
    ap.add_argument("--game-dir", type=Path, help="游戏安装目录（含 VectorThrust.exe）")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--patch", action="store_true", help="安装补丁")
    g.add_argument("--restore", action="store_true", help="还原原版")
    g.add_argument("--check", action="store_true", help="只检查状态")
    g.add_argument("--build", action="store_true",
                   help="离线：对 --input 生成补丁文件到 --output，不修改游戏目录")
    ap.add_argument("--input", type=Path, help="--build 的输入文件")
    ap.add_argument("--output", type=Path, help="--build 的输出文件")
    ap.add_argument("--force", action="store_true", help="允许未知版本（高级，谨慎）")
    ap.add_argument("--lang", choices=["zh", "en"], help="消息语言（默认中文）")
    args = ap.parse_args(argv)

    if args.lang:
        set_language(args.lang)

    if args.build:
        if not args.input or not args.output:
            print("--build 需要同时指定 --input 与 --output")
            return 2
        try:
            out = patcher.build_patch(args.input.read_bytes(),
                                      allow_unknown=args.force)
        except (patcher.PatchError, OSError) as exc:
            print("失败：%s" % exc)
            return 1
        args.output.write_bytes(out)
        print("已生成：%s\nSHA256：%s" % (args.output, patcher.sha256(out)))
        return 0

    game_dir = args.game_dir
    if game_dir is None:
        candidates = steam.find_game_dirs()
        if not candidates:
            print("未找到游戏目录，请用 --game-dir 指定。")
            return 2
        game_dir = candidates[0]
        print("自动定位到：%s" % game_dir)

    log = installer.Logger(callback=print)
    try:
        if args.check:
            info = installer.check(game_dir)
            print("状态：%(status)s\nSHA256：%(sha256)s\n备份：%(backup)s" % info)
            return CHECK_CODES.get(info["status"], 12)
        if args.restore:
            installer.restore(game_dir, log)
        else:
            installer.install(game_dir, log, allow_unknown=args.force)
        return 0
    except installer.InstallError as exc:
        print("失败：%s" % exc)
        return exc.code
    except patcher.PatchError as exc:
        print("失败：%s" % exc)
        return 1
    finally:
        log.close()


if __name__ == "__main__":
    sys.exit(main())
