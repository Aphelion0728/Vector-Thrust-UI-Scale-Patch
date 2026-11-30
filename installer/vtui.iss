; VectorThrust UI 缩放补丁 —— Inno Setup 标准安装向导
; 构建前先运行：python -m PyInstaller --noconfirm --clean VtuiPatchEngine.spec

#define AppName "VectorThrust UI Scaling Patch"
#define AppVersion "0.8.0"
#define AppId "{{B9E4F0C2-3D6A-4B7E-9C21-6A5D8E0F4A13}"
#define EngineExe "..\dist\VtuiPatchEngine.exe"

[Setup]
AppId={#AppId}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=vtui-patch
DefaultDirName={code:DetectGameDir}
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
DisableWelcomePage=no
DisableDirPage=no
DirExistsWarning=no
WizardStyle=modern
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
OutputDir=..\out
OutputBaseFilename=VtuiPatchSetup
Compression=lzma2/ultra64
SolidCompression=yes
CloseApplications=no
RestartApplications=no
UninstallDisplayName={#AppName}
SetupLogging=yes
; ArchitecturesAllowed default

[Languages]
Name: "chinesesimplified"; MessagesFile: "lang\ChineseSimplified.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[CustomMessages]
chinesesimplified.ErrNoGame=目录中没有找到 VectorThrust.exe，请选择正确的游戏安装目录。
chinesesimplified.AlreadyPatched=检测到该游戏已安装补丁。如需恢复原版，请在“应用和功能”中卸载本补丁。
chinesesimplified.UpgradeTitle=已安装补丁
chinesesimplified.UpgradeSubTitle=可以卸载旧补丁后重新安装
chinesesimplified.UpgradeDesc=检测到当前游戏已安装本补丁。继续会先还原原版，再安装此版本；这也适用于补丁升级。
chinesesimplified.UpgradeReinstall=卸载旧补丁并重新安装（推荐，可用于升级）
chinesesimplified.UpgradeKeep=不安装，保持现状
chinesesimplified.UpgradeCancelled=已取消安装，游戏保持当前状态。如需还原原版，请在“应用和功能”中卸载本补丁。
chinesesimplified.StatusRestore=正在卸载旧补丁并还原原版…
chinesesimplified.StatusPatch=正在生成并写入补丁…
chinesesimplified.ErrRestore=还原原版失败，请查看日志：%LOCALAPPDATA%\VtuiPatch\patch.log
chinesesimplified.Unsupported=当前 VectorThrust.exe 版本不受支持（SHA256 不符）。本补丁仅适用于 Steam 版原版。
chinesesimplified.ErrGameRunning=游戏正在运行，请先退出 VectorThrust 再继续。
chinesesimplified.ErrPermission=写入被拒绝（权限不足）。请以管理员身份重新运行安装程序。
chinesesimplified.ErrBackupConflict=已存在备份文件，但内容不是原版，已中止以免覆盖。
chinesesimplified.ErrGeneric=安装补丁失败，请查看日志：%LOCALAPPDATA%\VtuiPatch\patch.log
chinesesimplified.ErrRunEngine=无法启动补丁引擎。
chinesesimplified.EngineMissing=安装包内缺少补丁引擎，请重新下载。
chinesesimplified.PatchDone=补丁安装完成。建议先启动游戏确认菜单与 HUD 正常。

english.ErrNoGame=VectorThrust.exe was not found in the selected folder. Please choose the correct game folder.
english.AlreadyPatched=The patch is already installed. To restore the original, uninstall it from Apps & Features.
english.UpgradeTitle=Patch already installed
english.UpgradeSubTitle=Uninstall and reinstall the patch
english.UpgradeDesc=This game already has the patch installed. Continuing will restore the original file and then install this version; this also works as an upgrade.
english.UpgradeReinstall=Uninstall the old patch and reinstall (recommended, also for upgrades)
english.UpgradeKeep=Do not install, keep the current state
english.UpgradeCancelled=Installation cancelled; the game is unchanged. To restore the original, uninstall the patch from Apps & Features.
english.StatusRestore=Removing the old patch and restoring the original...
english.StatusPatch=Building and writing the patch...
english.ErrRestore=Failed to restore the original. See the log: %LOCALAPPDATA%\VtuiPatch\patch.log
english.Unsupported=This VectorThrust.exe version is not supported (SHA256 mismatch). Only the original Steam build is supported.
english.ErrGameRunning=The game is running. Please close VectorThrust and try again.
english.ErrPermission=Write denied (insufficient permissions). Please run the setup as administrator.
english.ErrBackupConflict=A backup file exists but is not the original build; aborted to avoid overwriting it.
english.ErrGeneric=Patching failed. See the log: %LOCALAPPDATA%\VtuiPatch\patch.log
english.ErrRunEngine=Unable to start the patch engine.
english.EngineMissing=The patch engine is missing from this package. Please download it again.
english.PatchDone=Patch installed. Launch the game to verify menus and HUD.

[Files]
Source: "{#EngineExe}"; DestDir: "{app}\_vtui_patch"; Flags: ignoreversion
Source: "{#EngineExe}"; Flags: dontcopy

[UninstallRun]
Filename: "{app}\_vtui_patch\VtuiPatchEngine.exe"; Parameters: "--restore --game-dir ""{app}"""; Flags: runhidden waituntilterminated; RunOnceId: "RestoreOriginal"

[UninstallDelete]
Type: filesandordirs; Name: "{app}\_vtui_patch"

[Code]
var
  UpgradePage: TInputOptionWizardPage;
  AlreadyInstalled: Boolean;
  ReinstallMode: Boolean;
  CheckDone: Boolean;

function PosFrom(const Sub, S: String; Start: Integer): Integer;
var
  Tail: String;
  P: Integer;
begin
  Result := 0;
  if Start > Length(S) then
    Exit;
  Tail := Copy(S, Start, Length(S) - Start + 1);
  P := Pos(Sub, Tail);
  if P > 0 then
    Result := Start + P - 1;
end;

function CheckGameDir(const Dir: String): String;
begin
  Result := '';
  if FileExists(Dir + '\VectorThrust.exe') then
    Result := Dir;
end;

function ScanLibraryFolders(const VdfFile: String): String;
var
  Lines: TArrayOfString;
  I, P, Q: Integer;
  Line, PathVal, Candidate: String;
begin
  Result := '';
  if not FileExists(VdfFile) then
    Exit;
  if not LoadStringsFromFile(VdfFile, Lines) then
    Exit;
  for I := 0 to GetArrayLength(Lines) - 1 do
  begin
    Line := Lines[I];
    if Pos('"path"', Line) > 0 then
    begin
      P := PosFrom('"', Line, Pos('"path"', Line) + 6);
      if P > 0 then
      begin
        Q := PosFrom('"', Line, P + 1);
        if Q > P then
        begin
          PathVal := Copy(Line, P + 1, Q - P - 1);
          StringChangeEx(PathVal, '\\', '\', True);
          Candidate := AddBackslash(PathVal) + 'steamapps\common\VectorThrust';
          Result := CheckGameDir(Candidate);
          if Result <> '' then
            Exit;
        end;
      end;
    end;
  end;
end;

function DetectGameDir(Param: String): String;
var
  SteamPath: String;
  Candidate: String;
begin
  Result := '';

  { 1. 安装程序自身所在目录（例如把安装包放入游戏目录） }
  Result := CheckGameDir(ExpandConstant('{src}'));
  if Result <> '' then
    Exit;

  { 2. Steam 注册表 + libraryfolders.vdf（支持多个库盘） }
  if RegQueryStringValue(HKCU, 'Software\Valve\Steam', 'SteamPath', SteamPath)
     or RegQueryStringValue(HKLM, 'SOFTWARE\WOW6432Node\Valve\Steam', 'InstallPath', SteamPath) then
  begin
    Candidate := CheckGameDir(AddBackslash(SteamPath) + 'steamapps\common\VectorThrust');
    if Candidate <> '' then
    begin
      Result := Candidate;
      Exit;
    end;
    Result := ScanLibraryFolders(AddBackslash(SteamPath) + 'steamapps\libraryfolders.vdf');
    if Result <> '' then
      Exit;
  end;

  { 3. 常见默认路径兜底 }
  Result := CheckGameDir(ExpandConstant('{sd}\Program Files (x86)\Steam\steamapps\common\VectorThrust'));
end;

function LangParam: String;
begin
  if ActiveLanguage = 'chinesesimplified' then
    Result := ' --lang=zh'
  else
    Result := ' --lang=en';
end;

function RunEngine(const Params: String; var Code: Integer): Boolean;
begin
  Result := Exec(ExpandConstant('{tmp}\VtuiPatchEngine.exe'), Params, '',
                 SW_HIDE, ewWaitUntilTerminated, Code);
end;

function EngineErrorText(Code: Integer): String;
begin
  case Code of
    20: Result := ExpandConstant('{cm:ErrGameRunning}');
    22: Result := ExpandConstant('{cm:Unsupported}');
    25: Result := ExpandConstant('{cm:ErrPermission}');
    23, 24: Result := ExpandConstant('{cm:ErrRestore}');
    26, 13: Result := ExpandConstant('{cm:ErrNoGame}');
    27: Result := ExpandConstant('{cm:ErrBackupConflict}');
    else Result := ExpandConstant('{cm:ErrGeneric}');
  end;
end;

procedure InitializeWizard;
begin
  UpgradePage := CreateInputOptionPage(wpSelectDir,
    ExpandConstant('{cm:UpgradeTitle}'),
    ExpandConstant('{cm:UpgradeSubTitle}'),
    ExpandConstant('{cm:UpgradeDesc}'),
    True, False);
  UpgradePage.Add(ExpandConstant('{cm:UpgradeReinstall}'));
  UpgradePage.Add(ExpandConstant('{cm:UpgradeKeep}'));
  UpgradePage.Values[0] := True;
end;

function ShouldSkipPage(PageID: Integer): Boolean;
begin
  Result := (PageID = UpgradePage.ID) and (not AlreadyInstalled);
end;

function CheckDir: Boolean;
var
  Code: Integer;
begin
  Result := True;
  AlreadyInstalled := False;
  ReinstallMode := False;
  CheckDone := True;

  if not FileExists(WizardDirValue + '\VectorThrust.exe') then
  begin
    MsgBox(ExpandConstant('{cm:ErrNoGame}'), mbError, MB_OK);
    Result := False;
    Exit;
  end;

  ExtractTemporaryFile('VtuiPatchEngine.exe');
  if not RunEngine('--check --game-dir "' + WizardDirValue + '"' + LangParam, Code) then
  begin
    MsgBox(ExpandConstant('{cm:ErrRunEngine}'), mbError, MB_OK);
    Result := False;
    Exit;
  end;

  case Code of
    10: ; // 原版，直接安装
    11: AlreadyInstalled := True; // 已装补丁，显示“卸载并重新安装”页
    12: begin
          MsgBox(ExpandConstant('{cm:Unsupported}'), mbError, MB_OK);
          Result := False;
        end;
    13, 26: begin
          MsgBox(ExpandConstant('{cm:ErrNoGame}'), mbError, MB_OK);
          Result := False;
        end;
    else begin
          MsgBox(ExpandConstant('{cm:ErrGeneric}'), mbError, MB_OK);
          Result := False;
        end;
  end;
end;

function NextButtonClick(CurPageID: Integer): Boolean;
begin
  Result := True;
  if CurPageID = wpSelectDir then
    Result := CheckDir
  else if CurPageID = UpgradePage.ID then
  begin
    if UpgradePage.Values[1] then
    begin
      MsgBox(ExpandConstant('{cm:UpgradeCancelled}'), mbInformation, MB_OK);
      Result := False;
    end
    else
      ReinstallMode := True;
  end;
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  Code: Integer;
begin
  if CurStep <> ssInstall then
    Exit;

  if not FileExists(ExpandConstant('{tmp}\VtuiPatchEngine.exe')) then
    ExtractTemporaryFile('VtuiPatchEngine.exe');

  { 静默安装时不会经过目录页，这里补做检测 }
  if not CheckDone then
  begin
    if not RunEngine('--check --game-dir "' + WizardDirValue + '"' + LangParam, Code) then
    begin
      MsgBox(ExpandConstant('{cm:ErrRunEngine}'), mbError, MB_OK);
      Abort;
    end;
    CheckDone := True;
    if Code = 11 then
      ReinstallMode := True
    else if Code <> 10 then
    begin
      MsgBox(EngineErrorText(Code), mbError, MB_OK);
      Abort;
    end;
  end;

  if ReinstallMode then
  begin
    WizardForm.StatusLabel.Caption := ExpandConstant('{cm:StatusRestore}');
    WizardForm.Refresh;
    if (not RunEngine('--restore --game-dir "' + WizardDirValue + '"' + LangParam, Code))
       or (Code <> 0) then
    begin
      MsgBox(EngineErrorText(Code), mbError, MB_OK);
      Abort;
    end;
  end;

  WizardForm.StatusLabel.Caption := ExpandConstant('{cm:StatusPatch}');
  WizardForm.Refresh;
  if (not RunEngine('--patch --game-dir "' + WizardDirValue + '"' + LangParam, Code))
     or (Code <> 0) then
  begin
    MsgBox(EngineErrorText(Code), mbError, MB_OK);
    Abort;
  end;
end;
