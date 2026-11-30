# -*- coding: utf-8 -*-
import sys

if len(sys.argv) > 1:
    # 带参数时走命令行模式（便于脚本化与自检）
    from vtui_patch.cli import main as cli_main

    sys.exit(cli_main())

from vtui_patch.gui import main as gui_main

gui_main()
