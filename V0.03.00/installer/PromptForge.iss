; -----------------------------------------------------------------
; PromptForge v0.3.1 - Inno Setup installer
;
; Payload = PyInstaller onedir, standalone (no system Python required).
;   stage\promptforge\promptforge.exe          (CLI, console)
;   stage\promptforge-gui\promptforge-gui.exe  (GUI, windowed)
;
; Per-user install. USER DATA IS PRESERVED: never delete
; %APPDATA%\PromptForge / PROMPTFORGE_DATA_DIR on update/uninstall.
;
; Build (requires Windows + Inno Setup `iscc`, run in a temp output dir,
; NOT inside the repo):
;   iscc /DAppVersion=<version> /DStageDir=<stage> /DOutputDir=<out> PromptForge.iss
;
; AppVersion MUST be supplied at build time (no default). Build fails if missing.
; NOT SIGNED: no digital certificate configured (documented reserve).
; -----------------------------------------------------------------

#ifndef AppVersion
  #error AppVersion is required. Pass /DAppVersion=<version> to ISCC.
#endif

#ifndef StageDir
  #define StageDir "stage"
#endif

#ifndef OutputDir
  #define OutputDir "{tmp}"
#endif

[Setup]
AppName=PromptForge Community
AppVersion={#AppVersion}
AppPublisher=NexaDiag
; Stable AppId GUID — keep constant across versions!
AppId={{C1A9F2D4-7E3B-4F6A-9C2D-5B8E1A7F3D60}
DefaultDirName={localappdata}\Programs\PromptForge
DefaultGroupName=PromptForge
OutputDir={#OutputDir}
OutputBaseFilename=PromptForge-Setup-{#AppVersion}
PrivilegesRequired=lowest
MinVersion=10.0
Uninstallable=yes
UninstallDisplayName=PromptForge Community
CloseApplications=force
; Signing NOT configured (no certificate); documented reserve, not signed artificially.
;   SignTool=...
;   SignedUninstaller=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Files]
; Full standalone payload. No exclusions that would drop Qt/PySide6 runtime.
Source: "{#StageDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Tasks]
Name: "desktopicon"; Description: "Create a &desktop shortcut"; GroupDescription: "Additional shortcuts:"

[Icons]
Name: "{group}\PromptForge"; Filename: "{app}\promptforge-gui\promptforge-gui.exe"; WorkingDir: "{app}\promptforge-gui"
Name: "{group}\PromptForge CLI"; Filename: "{app}\promptforge\promptforge.exe"; WorkingDir: "{app}\promptforge"
Name: "{autodesktop}\PromptForge"; Filename: "{app}\promptforge-gui\promptforge-gui.exe"; WorkingDir: "{app}\promptforge-gui"; Tasks: desktopicon

[Run]
Filename: "{app}\promptforge-gui\promptforge-gui.exe"; Description: "Launch PromptForge Community"; WorkingDir: "{app}\promptforge-gui"; Flags: nowait postinstall skipifsilent; Check: ShouldLaunchAfterInstall

[UninstallDelete]
; Delete only application files; NEVER user data (%APPDATA%\PromptForge).
Type: filesandordirs; Name: "{app}\*"

[Code]
// User data (PROMPTFORGE_DATA_DIR, default %APPDATA%\PromptForge) is NOT touched.
// library\, favorites.json, geometry.json, backups\ are preserved on update/uninstall.

function ShouldLaunchAfterInstall(): Boolean;
var
  ResultCode: Integer;
begin
  // Launch checkbox is controlled by the postinstall Run entry (checked by default).
  // Best-effort guard: skip launch if promptforge-gui.exe is already running.
  Result := True;
  // If the check fails for any reason, do not block the launch.
  if Exec(ExpandConstant('{cmd}'), '/C tasklist /FI "IMAGENAME eq promptforge-gui.exe" /NH | find /I "promptforge-gui.exe" >nul', '', SW_HIDE, ewWaitUntilTerminated, ResultCode) then
  begin
    if ResultCode = 0 then
      Result := False;
  end;
end;
