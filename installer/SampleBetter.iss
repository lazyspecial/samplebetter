; ─────────────────────────────────────────────────────────────────────────────
;  SampleBetter v2.0 — Inno Setup Installer Script
;  Produces: SampleBetter_Setup_2.0.0.exe
;
;  Requirements:
;    1. Run build_qt.bat first to produce dist\SampleBetter\
;    2. Install Inno Setup 6: https://jrsoftware.org/isinfo.php
;    3. Run: iscc SampleBetter.iss   (or open in Inno Setup IDE)
;
;  Output: installer\Output\SampleBetter_Setup_2.0.0.exe
; ─────────────────────────────────────────────────────────────────────────────

#define AppName      "SampleBetter"
#define AppVersion   "2.0.0"
#define AppPublisher "SampleBetter"
#define AppURL       "https://getsamplebetter.com"
#define AppExeName   "SampleBetter.exe"
#define AppId        "{{A1B2C3D4-E5F6-7890-ABCD-EF1234567890}"
; NOTE: Generate a fresh GUID for AppId using Tools > Generate GUID in Inno Setup IDE

[Setup]
AppId={#AppId}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher={#AppPublisher}
AppPublisherURL={#AppURL}
AppSupportURL={#AppURL}/support
AppUpdatesURL={#AppURL}/changelog
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
AllowNoIcons=yes
; Output
OutputDir=Output
OutputBaseFilename=SampleBetter_Setup_{#AppVersion}
; Compression
Compression=lzma2/ultra64
SolidCompression=yes
; Icon — use the app's ICO
SetupIconFile=..\src\samplebetter_icon.ico
; Appearance
WizardStyle=modern
WizardResizable=no
; Privileges — install to user folder by default (no UAC prompt needed)
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
; Windows version requirement
MinVersion=10.0.17763
; Code signing placeholder (sign the installer EXE with signtool after build)
; SignTool=signtool sign /fd SHA256 /tr http://timestamp.digicert.com /td SHA256 $f
; Uninstall
UninstallDisplayIcon={app}\{#AppExeName}
UninstallDisplayName={#AppName} {#AppVersion}

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon";    Description: "Create a &desktop shortcut";    GroupDescription: "Additional icons:"; Flags: unchecked
Name: "startupicon";   Description: "Start SampleBetter with &Windows"; GroupDescription: "Additional icons:"; Flags: unchecked

[Files]
; Main application folder (produced by PyInstaller --onedir)
Source: "..\src\dist\SampleBetter\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

; Legal docs — installed alongside the app
Source: "..\LICENSE";                  DestDir: "{app}\legal"; Flags: ignoreversion
Source: "..\THIRD_PARTY_LICENSES.txt"; DestDir: "{app}\legal"; Flags: ignoreversion
Source: "..\legal\EULA.md";            DestDir: "{app}\legal"; Flags: ignoreversion
Source: "..\legal\PRIVACY_POLICY.md";  DestDir: "{app}\legal"; Flags: ignoreversion

[Icons]
; Start menu
Name: "{group}\{#AppName}";            Filename: "{app}\{#AppExeName}"; IconFilename: "{app}\{#AppExeName}"
Name: "{group}\Uninstall {#AppName}";  Filename: "{uninstallexe}"
; Desktop (optional task)
Name: "{autodesktop}\{#AppName}";      Filename: "{app}\{#AppExeName}"; Tasks: desktopicon

[Registry]
; Startup with Windows (optional task)
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; \
  ValueType: string; ValueName: "{#AppName}"; \
  ValueData: """{app}\{#AppExeName}"""; \
  Tasks: startupicon; Flags: uninsdeletevalue

[Run]
; Offer to launch after install
Filename: "{app}\{#AppExeName}"; \
  Description: "Launch {#AppName} now"; \
  Flags: nowait postinstall skipifsilent

[UninstallRun]
; Clean up any leftover processes on uninstall
Filename: "taskkill.exe"; Parameters: "/F /IM {#AppExeName}"; Flags: runhidden; RunOnceId: "KillApp"

[Code]
// ── EULA acceptance page ─────────────────────────────────────────────────
var
  EulaPage: TOutputMsgMemoWizardPage;

procedure InitializeWizard;
var
  EulaText: AnsiString;
  EulaPath: string;
begin
  EulaPage := CreateOutputMsgMemoPage(
    wpLicense,
    'License Agreement',
    'Please read the following important information before continuing.',
    'Please read the End-User License Agreement. You must accept the terms '
    + 'of this agreement before continuing.',
    ''
  );

  // Try to load EULA from source tree during install build; fallback to inline
  EulaPath := ExpandConstant('{tmp}\eula_check.txt');
  EulaPage.RichEditViewer.Lines.Add('SAMPLEBETTER END-USER LICENSE AGREEMENT');
  EulaPage.RichEditViewer.Lines.Add('');
  EulaPage.RichEditViewer.Lines.Add(
    'Copyright (c) 2026 SampleBetter. All rights reserved.');
  EulaPage.RichEditViewer.Lines.Add('');
  EulaPage.RichEditViewer.Lines.Add(
    'This software is licensed, not sold. By installing SampleBetter you '
    + 'agree to the full End-User License Agreement available at:');
  EulaPage.RichEditViewer.Lines.Add('');
  EulaPage.RichEditViewer.Lines.Add('  https://getsamplebetter.com/eula');
  EulaPage.RichEditViewer.Lines.Add('');
  EulaPage.RichEditViewer.Lines.Add(
    'Key terms: personal/commercial music production use; up to 2 devices; '
    + 'no redistribution; 30-day refund policy; audio stays on your device.');
end;
