[Setup]
AppId={{C3F4B5D6-7E8A-4B9C-1D2E-3F4A5B6C7D8E}
AppName=GH Downloader (TUI)
AppVersion=2.1.0
DefaultDirName={autopf}\GH Downloader TUI
DefaultGroupName=GH Downloader TUI
OutputBaseFilename=GHDownloader-TUI-V2.1.0-Setup
ArchitecturesInstallIn64BitMode=x64compatible
SetupIconFile=icon.ico
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog

[Files]
Source: "dist\GH Downloader TUI\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs

[Icons]
Name: "{autoprograms}\GH Downloader TUI"; Filename: "{app}\GH Downloader TUI.exe"; IconFilename: "icon.ico"
Name: "{autodesktop}\GH Downloader TUI"; Filename: "{app}\GH Downloader TUI.exe"; IconFilename: "icon.ico"

[Run]
Filename: "{app}\GH Downloader TUI.exe"; Flags: postinstall nowait skipifsilent
