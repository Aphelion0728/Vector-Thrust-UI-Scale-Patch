# vtui-patch

VectorThrust（Steam 版）高分屏 UI 缩放补丁 —— 源码与图形安装向导。

游戏原生 UI 按 720p 像素布局，在高分辨率下使用游戏自带的 UI 缩放时，会出现
**菜单悬浮高亮错位、HUD 投影偏移** 等问题。本补丁把 UI 逻辑尺寸固定为 720p
（宽度按物理宽高比换算），并修正游戏内部若干处“物理鼠标坐标 / 物理视口尺寸”
与“逻辑 UI 坐标”混用的问题。

> 本仓库只包含补丁源码，不包含任何游戏文件。请使用你自己合法拥有的游戏副本。

## 修复内容

- 菜单悬浮高亮（主菜单、各子菜单、暂停界面、Hangar/Shop、Options 等）
- 鼠标点击命中（移动/按下/松开注入层统一换算为逻辑坐标）
- HUD 世界→屏幕投影（速度、高度、航向带、锁定框、指向箭头等）

## 支持版本

仅支持 Steam 版原版 `VectorThrust.exe`：

```
SHA256 cf109d14a793ca8dbe34b8a10d29e1da6152d7f97ad24d8d2d7612efea676e48
```

其他版本会因字节校验不匹配而拒绝打补丁。

## 使用方式

### 方式一：标准安装向导（Inno Setup）

1. 下载 `VtuiPatchSetup.exe`（Release 页或自行构建）；
2. 退出游戏；
3. 运行安装程序，选择游戏目录（默认自动检测 Steam 库）；
4. 下一步即自动校验版本、备份并安装补丁；若检测到已安装旧补丁，
   会出现“卸载并重新安装”页面，可用于补丁升级；
5. 在 Windows“应用和功能”中卸载本补丁即可自动还原原版。

### 方式二：便携版向导

运行 `VtuiPatch.exe`，选择目录后点击“安装补丁 / 还原原版”。

界面支持**中文 / English** 切换：右上角语言下拉框，启动时按系统界面语言自动选择。

备份文件：`VectorThrust.exe.vtui.bak`（与 EXE 同目录）。

### 方式三：命令行

```powershell
pip install -r requirements.txt
$env:PYTHONPATH = "src"

python -m vtui_patch.cli --check      # 查看状态（退出码：10 原版 / 11 已打补丁）
python -m vtui_patch.cli --patch      # 安装补丁
python -m vtui_patch.cli --restore    # 还原原版
# 可用 --game-dir "D:\...\common\VectorThrust" 手动指定目录
```

## 构建

需要 Python 3.10+ 与 [Inno Setup 6](https://jrsoftware.org/isinfo.php)（仅构建标准安装包时需要）。

```powershell
pip install -r requirements.txt -r requirements-build.txt

python -m PyInstaller --noconfirm --clean VtuiPatch.spec        # 便携版
python -m PyInstaller --noconfirm --clean VtuiPatchEngine.spec  # 命令行引擎
& "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" ".\installer\vtui.iss"
```

或直接运行 `.\build.ps1`（会自动查找 ISCC）。

产物：`dist\VtuiPatch.exe`（便携版）、`out\VtuiPatchSetup.exe`（标准安装包）。

> `installer/lang/ChineseSimplified.isl` 来自 Inno Setup 社区翻译
> （kira-96/Inno-Setup-Chinese-Simplified-Translation）。

## 原理简述

1. 在 EXE 末尾新增 PE 节 `.vtui`，存放桩代码与全局变量（物理/逻辑宽高）；
2. 挂钩 MyGUI 设置视口尺寸处，把逻辑高度固定为 720，宽度 = 物理宽 × 720 / 物理高；
3. 在输入层（鼠标 move/press/release）与游戏自绘 UI 的鼠标存储点注入缩放桩，
   把物理坐标换算为逻辑坐标；
4. HUD 投影中把 `Ogre::Viewport::getActualWidth/Height`（物理尺寸）替换为逻辑尺寸。

## 目录结构

```
src/vtui_patch/patcher.py     补丁核心（点位、汇编桩、PE 写入）
src/vtui_patch/installer.py   校验 / 备份 / 安装 / 还原 / 日志
src/vtui_patch/steam.py       Steam 目录探测
src/vtui_patch/i18n.py        中英文案
src/vtui_patch/gui.py         tkinter 便携版向导
src/vtui_patch/cli.py         命令行入口
src/vtp_cli.py                命令行引擎入口（供 Inno 调用）
installer/vtui.iss            Inno Setup 标准安装向导脚本
```

## 已知限制

- 目标 UI 逻辑尺寸固定为 720p（缩放系数 = 物理高度 / 720）；
- 仅针对上述 SHA256 的版本，游戏更新后需重新适配点位；
- 写入游戏目录可能需要管理员权限（若游戏装在 Program Files）。

## 免责声明

本工具仅供个人学习与单机游戏体验优化使用。请勿分发游戏本体文件或修改后的
EXE；由此产生的任何后果由使用者自行承担。

## License

MIT
