; Script de Inno Setup 6. Antes ejecuta .\build.ps1 para generar dist\LinkSaver.
; Compilar: abrir este archivo en Inno Setup y pulsar Compilar (Ctrl+F9),
; o:  & "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" installer.iss
; Resultado: installer_output\LinkSaver-Setup-1.0.0.exe

#define AppName "Link Saver"
#define AppVersion "1.0.0"
#define AppExe "LinkSaver.exe"

[Setup]
AppId={{B3F2A6D4-6C1E-4E6B-9A57-5A0D1C7E4F21}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=Mauricio Celesta
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
OutputDir=installer_output
OutputBaseFilename=LinkSaver-Setup-{#AppVersion}
Compression=lzma2
SolidCompression=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
UninstallDisplayIcon={app}\{#AppExe}
WizardStyle=modern

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "dist\LinkSaver\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#AppName}"; Filename: "{app}\{#AppExe}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExe}"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent
