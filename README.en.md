<div align="center">

# VectorThrust UI Scaling Patch

[中文](README.md) | **English**

**Put VectorThrust's UI back where it belongs on high-DPI displays.**

<a href="https://github.com/Aphelion0728/Vector-Thrust-UI-Scale-Patch/releases/latest"><img alt="Latest release" src="https://img.shields.io/github/v/release/Aphelion0728/Vector-Thrust-UI-Scale-Patch?style=flat-square&color=3ec46d"></a>
<a href="https://github.com/Aphelion0728/Vector-Thrust-UI-Scale-Patch/releases"><img alt="Release date" src="https://img.shields.io/github/release-date/Aphelion0728/Vector-Thrust-UI-Scale-Patch?style=flat-square&color=3ec46d"></a>
<a href="https://github.com/Aphelion0728/Vector-Thrust-UI-Scale-Patch/commits/main"><img alt="Last commit" src="https://img.shields.io/github/last-commit/Aphelion0728/Vector-Thrust-UI-Scale-Patch?style=flat-square&color=3ec46d"></a>
<a href="https://github.com/Aphelion0728/Vector-Thrust-UI-Scale-Patch/releases"><img alt="Total downloads" src="https://img.shields.io/github/downloads/Aphelion0728/Vector-Thrust-UI-Scale-Patch/total?style=flat-square&color=3ec46d"></a>
<a href="https://github.com/Aphelion0728/Vector-Thrust-UI-Scale-Patch/stargazers"><img alt="GitHub stars" src="https://img.shields.io/github/stars/Aphelion0728/Vector-Thrust-UI-Scale-Patch?style=flat-square"></a>
<a href="https://github.com/Aphelion0728/Vector-Thrust-UI-Scale-Patch/forks"><img alt="Forks" src="https://img.shields.io/github/forks/Aphelion0728/Vector-Thrust-UI-Scale-Patch?style=flat-square&color=0078D6"></a>
<a href="https://github.com/Aphelion0728/Vector-Thrust-UI-Scale-Patch/issues"><img alt="Issues" src="https://img.shields.io/github/issues/Aphelion0728/Vector-Thrust-UI-Scale-Patch?style=flat-square&color=0078D6"></a>
<img alt="Windows · Steam" src="https://img.shields.io/badge/Windows-Steam%20build-0078D6?style=flat-square&logo=windows&logoColor=white">
<img alt="UI logical size 720p" src="https://img.shields.io/badge/UI-720p%20logical-8A5A44?style=flat-square">
<img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white">
<a href="LICENSE"><img alt="License MIT" src="https://img.shields.io/github/license/Aphelion0728/Vector-Thrust-UI-Scale-Patch?style=flat-square&color=blue"></a>

[Download](#download) · [What it fixes](#what-it-fixes) · [Install](#install) · [Usage](#usage) · [FAQ](#faq) · [中文](README.md)

<a href="https://github.com/Aphelion0728/Vector-Thrust-UI-Scale-Patch/releases/download/v0.8/VTUIPatch_Setup.exe"><img alt="Download the standard installer" src="https://img.shields.io/badge/Download-VTUIPatch__Setup.exe-3ec46d?style=for-the-badge&logo=windows&logoColor=white"></a>

</div>

---

**VectorThrust UI Scaling Patch (vtui-patch)** fixes the UI scaling drift that VectorThrust (Steam) shows on high-DPI displays. The game lays out its interface on a 720p pixel grid; once the built-in UI scaling is enabled at higher resolutions, menu hover highlights, mouse hit-testing, and HUD projection all fall out of alignment. This patch pins the logical UI size to 720p (with the width derived from the physical aspect ratio) and corrects several places where the game mixes physical mouse coordinates or physical viewport dimensions with logical UI coordinates.

> This repository contains the patch source and installer only. It does not include any game files. Use your own legally owned copy of the game.

## Download

**Version 0.8 (patch v11)** · Windows · Steam build of VectorThrust only

| Source | Download | Purpose |
| :--- | :--- | :--- |
| **GitHub Releases** | [Open the v0.8 release](https://github.com/Aphelion0728/Vector-Thrust-UI-Scale-Patch/releases/tag/v0.8) | Release notes and all assets |
| **Standard installer** | [Download VTUIPatch_Setup.exe](https://github.com/Aphelion0728/Vector-Thrust-UI-Scale-Patch/releases/download/v0.8/VTUIPatch_Setup.exe) | Recommended; includes uninstall and automatic restore |
| **Source** | [Browse the repository](https://github.com/Aphelion0728/Vector-Thrust-UI-Scale-Patch) | Build the portable wizard, CLI, or installer yourself |

Windows users can download **`VTUIPatch_Setup.exe`** and run it. The installer bundles the patch engine, so no separate Python installation is needed.

### Portable wizard

The portable wizard is built from source and produced as `dist\VtuiPatch.exe`. It does not register an uninstaller, which makes it a good fit if you prefer to manage the files yourself. See [Build](#build) for the commands.

## What it fixes

VectorThrust's native UI is laid out on a 720p pixel grid. At higher resolutions, even with the game's own UI scaling enabled, menu rendering and the actual mouse position still use different coordinate systems. The patch addresses three areas:

- **Menu hover highlights** — highlights line up with the cursor in the main menu, submenus, pause screen, Hangar/Shop, Options, and related screens.
- **Mouse hit-testing** — the move, press, and release injection layers convert to logical coordinates consistently, so clicks land where you expect.
- **HUD world-to-screen projection** — speed, altitude, heading tape, target box, pointing arrow, and similar elements project using the logical viewport size.

The patch only corrects coordinate and viewport conversions. It does not modify the game's UI assets or art resources.

## Supported version

Only the original Steam build of `VectorThrust.exe` is supported:

```text
SHA256 cf109d14a793ca8dbe34b8a10d29e1da6152d7f97ad24d8d2d7612efea676e48
```

Other builds are rejected when the byte check fails. When the game updates, the patch offsets need to be re-adapted.

## Install

Close the game before installing, upgrading, or restoring.

### Method 1: standard installer (recommended)

1. Download `VTUIPatch_Setup.exe` from [Releases](https://github.com/Aphelion0728/Vector-Thrust-UI-Scale-Patch/releases).
2. Run the installer and select the game folder. It auto-detects Steam libraries and also lets you browse manually.
3. Continue through the wizard. It verifies the version, saves the original as `VectorThrust.exe.vtui.bak`, and writes the patch.
4. If an older patch is detected, the wizard offers an "uninstall and reinstall" page that also works as an upgrade.
5. To revert, uninstall the patch from Windows Apps & Features; the original is restored automatically.

### Method 2: portable wizard

1. Build the portable wizard as described in [Build](#build).
2. Close the game and run `dist\VtuiPatch.exe`.
3. Select the game folder, then choose **Install patch** or **Restore original**.
4. Use the language dropdown in the top-right corner to switch between Chinese and English. On launch, it follows your Windows display language.

### Method 3: command line

```powershell
pip install -r requirements.txt
$env:PYTHONPATH = "src"

python -m vtui_patch.cli --check      # status (exit code: 10 original / 11 patched)
python -m vtui_patch.cli --patch      # install the patch
python -m vtui_patch.cli --restore    # restore the original
# Add --game-dir "D:\...\common\VectorThrust" to point at the game manually
```

## Usage

### Verify the patch

Start the game and check that:

- menu hover highlights follow the cursor;
- clicking menu entries, Hangar/Shop, and Options hits the right controls;
- the HUD speed, altitude, heading tape, target box, and pointing arrow line up correctly.

### Update, remove, and restore

| Action | What happens |
| :--- | :--- |
| **Install patch** | Verifies the build, backs up the original, and patches `VectorThrust.exe` in place. The patch itself does not modify other game files. |
| **Standard installer** | Also writes `_vtui_patch\VtuiPatchEngine.exe`, which the uninstaller uses to restore the original. |
| **Upgrade** | The standard wizard restores the old patch before installing the new one. With the portable wizard, choose **Restore original** first, then install the new version. |
| **Restore original** | Writes `VectorThrust.exe.vtui.bak` back and verifies its SHA256. |
| **Uninstall** | Use Apps & Features for the standard installer; the original is restored automatically. |

### Logs

If installing or restoring fails, check:

```text
%LOCALAPPDATA%\VtuiPatch\patch.log
```

## How it works

1. A new PE section named `.vtui` is appended to the executable and holds the stub code and globals for the physical and logical dimensions.
2. The MyGUI viewport setup is hooked so the logical height is fixed at 720 and the width is `physical width × 720 / physical height`.
3. Scaling stubs are injected into the input layer (mouse move, press, and release) and into the spots where the game stores mouse positions for its custom-drawn UI, converting physical coordinates to logical coordinates.
4. In HUD projection, `Ogre::Viewport::getActualWidth/Height` (physical size) is replaced with the logical size.

## FAQ

<details>
<summary><b>Can I keep using the patch after a game update?</b></summary>

No. The patch verifies the original SHA256, so a changed executable is rejected. Steam usually overwrites a modified EXE during an update. Wait for the patch to be adapted to the new build, and do not overwrite the updated executable with an old backup.

</details>

<details>
<summary><b>The installer says my version is unsupported. What now?</b></summary>

The SHA256 of your `VectorThrust.exe` does not match the supported original. Make sure you are using the unmodified Steam build and compare the hash above. Other releases and modified executables are out of scope.

</details>

<details>
<summary><b>Do I need administrator rights?</b></summary>

Only if the game is installed under a protected folder such as `Program Files`. If writing is denied, run the installer as administrator.

</details>

<details>
<summary><b>Which files does the patch change?</b></summary>

It patches `VectorThrust.exe` in place and keeps `VectorThrust.exe.vtui.bak` next to it. The standard installer also writes `_vtui_patch\VtuiPatchEngine.exe` for the uninstaller.

</details>

<details>
<summary><b>Can I restore without uninstalling?</b></summary>

Yes. Choose **Restore original** in the portable wizard, use `--restore` in the CLI, or uninstall the standard installer. Close the game before restoring.

</details>

<details>
<summary><b>Does it support other versions or platforms?</b></summary>

Only the original Steam `VectorThrust.exe` listed above. Other releases, modified executables, and non-Windows platforms are out of scope.

</details>

## Build

Python 3.10+ is required. Building the standard installer also needs [Inno Setup 6](https://jrsoftware.org/isinfo.php).

```powershell
pip install -r requirements.txt -r requirements-build.txt

python -m PyInstaller --noconfirm --clean VtuiPatch.spec        # portable wizard
python -m PyInstaller --noconfirm --clean VtuiPatchEngine.spec  # CLI engine
& "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" ".\installer\vtui.iss"
```

You can also run `.\build.ps1`, which locates ISCC automatically.

Outputs: `dist\VtuiPatch.exe` (portable wizard) and `out\VtuiPatchSetup.exe` (standard installer).

> `installer/lang/ChineseSimplified.isl` comes from the Inno Setup community translation by kira-96/Inno-Setup-Chinese-Simplified-Translation.

## Project layout

```text
src/vtui_patch/patcher.py     Patch core (offsets, assembly stubs, PE writing)
src/vtui_patch/installer.py   Verify / back up / install / restore / logging
src/vtui_patch/steam.py       Steam folder detection
src/vtui_patch/i18n.py        Chinese and English strings
src/vtui_patch/gui.py         tkinter portable wizard
src/vtui_patch/cli.py         Command-line entry point
src/vtp_gui.py                Portable wizard entry point
src/vtp_cli.py                CLI engine entry point (called by Inno Setup)
installer/vtui.iss            Inno Setup script for the standard installer
```

## Known limitations

- The logical UI size is fixed at 720p (scale factor = physical height / 720); custom logical resolutions are not supported.
- Only the SHA256 listed above is supported. A game update changes the executable and requires new patch offsets.
- Writing to the game folder may require administrator rights if the game is installed under `Program Files`.

## Disclaimer

This tool is intended for personal learning and single-player quality-of-life use. Do not redistribute game files or modified executables. You are responsible for any consequences of using it.

## License

[MIT](LICENSE)

---

<div align="center">
<sub>VectorThrust UI Scaling Patch · Unofficial patch. Not affiliated with the VectorThrust developers or publisher.</sub>
</div>
