; ─────────────────────────────────────────────────────────────────
; PromptForge v0.3.0 — Inno Setup installer  **CONSTRUCTION LOT 2**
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
;   iscc /DAppVersion=0.3.0rc1 /DStageDir=<stage> /DOutputDir=<out> PromptForge.iss
;
; Version is supplied at build time (default 0.3.0rc1 for this candidate).
; NOT SIGNED: no digital certificate configured (documented reserve).
; ─────────────────────────────────────────────────────────────────

#ifndef AppVersion
  #define AppVersion "0.3.0rc1"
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
AppId={{C1A9F2D4-7E3B-4F6A-9C2D-5B8E1A7F3D60}}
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

[Icons]
Name: "{group}\PromptForge"; Filename: "{app}\promptforge-gui\promptforge-gui.exe"; WorkingDir: "{app}\promptforge-gui"
Name: "{group}\PromptForge CLI"; Filename: "{app}\promptforge\promptforge.exe"; WorkingDir: "{app}\promptforge"

[UninstallDelete]
; Delete only application files; NEVER user data (%APPDATA%\PromptForge).
Type: filesandordirs; Name: "{app}\*"

[Code]
// User data (PROMPTFORGE_DATA_DIR, default %APPDATA%\PromptForge) is NOT touched.
// library\, favorites.json, geometry.json, backups\ are preserved on update/uninstall.
