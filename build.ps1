param(
    [switch]$SkipInstall
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Push-Location $root
try {
    if (-not $SkipInstall) {
        python -m pip install --disable-pip-version-check -r requirements.txt -r requirements-build.txt
    }

    # 1) 便携版（tkinter 向导 + CLI）
    python -m PyInstaller --noconfirm --clean VtuiPatch.spec
    # 2) 供 Inno Setup 调用的命令行引擎
    python -m PyInstaller --noconfirm --clean VtuiPatchEngine.spec

    # 3) 标准安装向导（需要 Inno Setup 6）
    $candidates = @(
        "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe",
        "C:\Program Files (x86)\Inno Setup 6\ISCC.exe",
        "C:\Program Files\Inno Setup 6\ISCC.exe"
    )
    $iscc = $candidates | Where-Object { Test-Path $_ } | Select-Object -First 1
    if (-not $iscc) {
        Write-Warning "未找到 Inno Setup 6 的 ISCC.exe，跳过安装包构建。"
    } else {
        & $iscc ".\installer\vtui.iss"
        if ($LASTEXITCODE -ne 0) { throw "Inno Setup 编译失败（$LASTEXITCODE）" }
    }

    Write-Host ""
    Write-Host "构建完成："
    Write-Host "  $root\dist\VtuiPatch.exe        便携版"
    Write-Host "  $root\dist\VtuiPatchEngine.exe  命令行引擎"
    if ($iscc) { Write-Host "  $root\out\VtuiPatchSetup.exe   标准安装向导" }
} finally {
    Pop-Location
}
