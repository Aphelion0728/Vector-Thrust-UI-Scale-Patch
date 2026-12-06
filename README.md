<div align="center">

# VectorThrust UI 缩放补丁

**中文** | [English](README.en.md)

**让高分屏下的 VectorThrust UI 保持正常大小。**

<a href="https://github.com/Aphelion0728/Vector-Thrust-UI-Scale-Patch/releases/latest"><img alt="Latest release" src="https://img.shields.io/github/v/release/Aphelion0728/Vector-Thrust-UI-Scale-Patch?style=flat-square&color=3ec46d"></a>
<a href="https://github.com/Aphelion0728/Vector-Thrust-UI-Scale-Patch/releases"><img alt="发布日期" src="https://img.shields.io/github/release-date/Aphelion0728/Vector-Thrust-UI-Scale-Patch?style=flat-square&color=3ec46d"></a>
<a href="https://github.com/Aphelion0728/Vector-Thrust-UI-Scale-Patch/commits/main"><img alt="最后提交" src="https://img.shields.io/github/last-commit/Aphelion0728/Vector-Thrust-UI-Scale-Patch?style=flat-square&color=3ec46d"></a>
<a href="https://github.com/Aphelion0728/Vector-Thrust-UI-Scale-Patch/releases"><img alt="总下载量" src="https://img.shields.io/github/downloads/Aphelion0728/Vector-Thrust-UI-Scale-Patch/total?style=flat-square&color=3ec46d"></a>
<a href="https://github.com/Aphelion0728/Vector-Thrust-UI-Scale-Patch/stargazers"><img alt="GitHub stars" src="https://img.shields.io/github/stars/Aphelion0728/Vector-Thrust-UI-Scale-Patch?style=flat-square"></a>
<a href="https://github.com/Aphelion0728/Vector-Thrust-UI-Scale-Patch/forks"><img alt="Forks" src="https://img.shields.io/github/forks/Aphelion0728/Vector-Thrust-UI-Scale-Patch?style=flat-square&color=0078D6"></a>
<a href="https://github.com/Aphelion0728/Vector-Thrust-UI-Scale-Patch/issues"><img alt="Issues" src="https://img.shields.io/github/issues/Aphelion0728/Vector-Thrust-UI-Scale-Patch?style=flat-square&color=0078D6"></a>
<img alt="Windows · Steam" src="https://img.shields.io/badge/Windows-Steam%20build-0078D6?style=flat-square&logo=windows&logoColor=white">
<img alt="UI logical size 720p" src="https://img.shields.io/badge/UI-720p%20logical-8A5A44?style=flat-square">
<img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white">
<a href="LICENSE"><img alt="License MIT" src="https://img.shields.io/github/license/Aphelion0728/Vector-Thrust-UI-Scale-Patch?style=flat-square&color=blue"></a>

<a href="https://github.com/Aphelion0728/Vector-Thrust-UI-Scale-Patch/releases/download/v0.8/VTUIPatch_Setup.exe"><img alt="下载标准安装包" src="https://img.shields.io/badge/Download-VTUIPatch__Setup.exe-3ec46d?style=for-the-badge&logo=windows&logoColor=white"></a>

[下载](#下载) · [修复内容](#修复内容) · [安装](#安装) · [使用](#使用) · [常见问题](#常见问题)

</div>

---

**VectorThrust UI 缩放补丁（vtui-patch）** 用于修复 VectorThrust（Steam 版）在高分屏下的 UI 过小的问题。游戏原生界面按 720p 像素布局；启用游戏自带的 UI 缩放后，菜单悬浮高亮、鼠标命中和 HUD 投影会出现偏移。本补丁把 UI 逻辑尺寸固定为 720p（宽度按物理宽高比换算），并修正游戏内部若干处把“物理鼠标坐标 / 物理视口尺寸”直接当作“逻辑 UI 坐标”使用的问题。

> 本仓库只包含补丁源码与安装向导，不包含任何游戏文件。请使用你自己合法拥有的游戏副本。

## 下载

**版本 0.8（补丁 v11）** · Windows · 仅限 Steam 版 VectorThrust

| 来源 | 下载入口 | 用途 |
| :--- | :--- | :--- |
| **GitHub Releases** | [打开 v0.8 发行页](https://github.com/Aphelion0728/Vector-Thrust-UI-Scale-Patch/releases/tag/v0.8) | 发行说明与全部附件 |
| **标准安装包** | [下载 VTUIPatch_Setup.exe](https://github.com/Aphelion0728/Vector-Thrust-UI-Scale-Patch/releases/download/v0.8/VTUIPatch_Setup.exe) | 推荐；含卸载与自动还原 |
| **源码** | [浏览仓库](https://github.com/Aphelion0728/Vector-Thrust-UI-Scale-Patch) | 自行构建便携版、命令行版或安装包 |

Windows 用户下载 **`VTUIPatch_Setup.exe`** 后运行即可。安装包已内置补丁引擎，不需要单独安装 Python。

### 便携版

便携向导需要从源码构建，产物为 `dist\VtuiPatch.exe`。它不写入卸载项，适合想手动管理文件或直接体验安装过程的用户。构建方法见[构建](#构建)。

## 修复内容

游戏原生 UI 按 720p 像素布局。分辨率提高后，即使开启游戏自带的 UI 缩放，菜单绘制位置与鼠标实际位置仍会使用不同的坐标体系。本补丁处理以下三类问题：

- **菜单悬浮高亮**：主菜单、各子菜单、暂停界面、Hangar/Shop、Options 等界面的高亮位置与鼠标对齐。
- **鼠标点击命中**：鼠标移动、按下、松开注入层统一换算为逻辑坐标，避免点击位置偏移。
- **HUD 世界→屏幕投影**：速度、高度、航向带、锁定框、指向箭头等 HUD 元素使用逻辑视口尺寸投影。

补丁只修正坐标与视口换算，不修改游戏的界面资源或美术素材。

## 支持版本

仅支持 Steam 版原版 `VectorThrust.exe`：

```text
SHA256 cf109d14a793ca8dbe34b8a10d29e1da6152d7f97ad24d8d2d7612efea676e48
```

其他版本会因字节校验不匹配而拒绝打补丁。游戏更新后，需要重新适配补丁点位。

## 安装

安装、升级或还原前，请先退出游戏。

### 方式一：标准安装向导（推荐）

1. 从 [Releases](https://github.com/Aphelion0728/Vector-Thrust-UI-Scale-Patch/releases) 下载 `VTUIPatch_Setup.exe`；
2. 运行安装程序，选择游戏目录。安装程序默认自动检测 Steam 库，也可以手动浏览；
3. 点击下一步，安装程序会校验版本、把原文件备份为 `VectorThrust.exe.vtui.bak`，然后写入补丁；
4. 若检测到已安装旧补丁，会出现“卸载旧补丁并重新安装”页面，选择该项即可完成补丁升级；
5. 在 Windows“应用和功能”中卸载本补丁，会自动还原原版。

### 方式二：便携版向导

1. 按[构建](#构建)说明生成 `dist\VtuiPatch.exe`；
2. 退出游戏，运行 `VtuiPatch.exe`；
3. 选择游戏目录，点击“安装补丁”或“还原原版”；
4. 界面右上角可切换中文 / English，启动时按系统界面语言自动选择。

### 方式三：命令行

```powershell
pip install -r requirements.txt
$env:PYTHONPATH = "src"

python -m vtui_patch.cli --check      # 查看状态（退出码：10 原版 / 11 已打补丁）
python -m vtui_patch.cli --patch      # 安装补丁
python -m vtui_patch.cli --restore    # 还原原版
# 可用 --game-dir "D:\...\common\VectorThrust" 手动指定目录
```

## 使用

### 验证补丁

启动游戏后检查：

- 菜单悬浮高亮与鼠标位置一致；
- 点击菜单项、Hangar/Shop 和 Options 时命中正确；
- HUD 的速度、高度、航向带、锁定框和指向箭头没有偏移。

### 更新、卸载与恢复

| 操作 | 实际影响 |
| :--- | :--- |
| **安装补丁** | 校验版本、备份原版，并原地写入 `VectorThrust.exe`。补丁本身不改动其他游戏文件。 |
| **标准安装包** | 额外写入 `_vtui_patch\VtuiPatchEngine.exe`，供卸载时自动还原。 |
| **升级补丁** | 标准向导会先还原旧补丁再安装新版本；便携版请先点“还原原版”，再安装新版本。 |
| **还原原版** | 从 `VectorThrust.exe.vtui.bak` 写回，并校验 SHA256。 |
| **卸载标准安装包** | 在“应用和功能”中卸载，删除 `_vtui_patch` 目录并自动还原原版。 |

### 日志

安装或还原失败时，查看：

```text
%LOCALAPPDATA%\VtuiPatch\patch.log
```

## 工作原理

1. 在 EXE 末尾新增 PE 节 `.vtui`，存放桩代码与全局变量（物理 / 逻辑宽高）；
2. 挂钩 MyGUI 设置视口尺寸处，把逻辑高度固定为 720，宽度 = 物理宽 × 720 / 物理高；
3. 在输入层（鼠标 move / press / release）与游戏自绘 UI 的鼠标存储点注入缩放桩，把物理坐标换算为逻辑坐标；
4. HUD 投影中把 `Ogre::Viewport::getActualWidth/Height`（物理尺寸）替换为逻辑尺寸。

## 常见问题

<details>
<summary><b>游戏更新后还能继续使用吗？</b></summary>

不能直接沿用。补丁会校验原版 SHA256，游戏更新后 `VectorThrust.exe` 的字节会变化，补丁会被拒绝。Steam 通常会在更新时覆盖已修改的 EXE；请等待补丁适配新版本，不要用旧备份覆盖更新后的文件。

</details>

<details>
<summary><b>安装时提示“版本不受支持”怎么办？</b></summary>

说明当前 `VectorThrust.exe` 的 SHA256 与受支持原版不一致。请确认使用的是未修改的 Steam 原版，并核对上方的 SHA256。其他发行版本或经过修改的 EXE 不在支持范围内。

</details>

<details>
<summary><b>需要管理员权限吗？</b></summary>

只有游戏安装在 `Program Files` 等受保护目录时才需要。如果提示写入被拒绝，请以管理员身份重新运行安装程序。

</details>

<details>
<summary><b>补丁会修改哪些文件？</b></summary>

补丁只原地修改 `VectorThrust.exe`，并在同目录保留 `VectorThrust.exe.vtui.bak`。标准安装包会额外写入 `_vtui_patch\VtuiPatchEngine.exe`，用于卸载时还原。

</details>

<details>
<summary><b>可以只还原、不卸载吗？</b></summary>

可以。便携版点击“还原原版”，命令行使用 `--restore`；标准安装包也可以直接卸载。还原前请先退出游戏。

</details>

<details>
<summary><b>支持其他版本或平台吗？</b></summary>

仅支持上方列出的 Steam 版原版 `VectorThrust.exe`。其他发行版本、经过修改的 EXE 以及非 Windows 平台不在支持范围内。

</details>

## 构建

需要 Python 3.10+；构建标准安装包还需要 [Inno Setup 6](https://jrsoftware.org/isinfo.php)。

```powershell
pip install -r requirements.txt -r requirements-build.txt

python -m PyInstaller --noconfirm --clean VtuiPatch.spec        # 便携版
python -m PyInstaller --noconfirm --clean VtuiPatchEngine.spec  # 命令行引擎
& "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" ".\installer\vtui.iss"
```

也可以直接运行 `.\build.ps1`（会自动查找 ISCC）。

产物：`dist\VtuiPatch.exe`（便携版）、`out\VtuiPatchSetup.exe`（标准安装包）。

> `installer/lang/ChineseSimplified.isl` 来自 Inno Setup 社区翻译（kira-96/Inno-Setup-Chinese-Simplified-Translation）。

## 目录结构

```text
src/vtui_patch/patcher.py     补丁核心（点位、汇编桩、PE 写入）
src/vtui_patch/installer.py   校验 / 备份 / 安装 / 还原 / 日志
src/vtui_patch/steam.py       Steam 目录探测
src/vtui_patch/i18n.py        中英文案
src/vtui_patch/gui.py         tkinter 便携版向导
src/vtui_patch/cli.py         命令行入口
src/vtp_gui.py                便携版入口
src/vtp_cli.py                命令行引擎入口（供 Inno 调用）
installer/vtui.iss            Inno Setup 标准安装向导脚本
```

## 已知限制

- 目标 UI 逻辑尺寸固定为 720p（缩放系数 = 物理高度 / 720），不支持自定义其他逻辑分辨率；
- 仅针对上述 SHA256 的版本，游戏更新后需重新适配点位；
- 若游戏装在 `Program Files`，写入游戏目录可能需要管理员权限。

## 免责声明

本工具仅供个人学习与单机游戏体验优化使用。请勿分发游戏本体文件或修改后的 EXE；由此产生的任何后果由使用者自行承担。

## License

[MIT](LICENSE)

---

<div align="center">
<sub>VectorThrust UI 缩放补丁 · 非官方补丁，与 VectorThrust 开发者及发行商无隶属关系。</sub>
</div>
