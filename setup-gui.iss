[Setup]
AppId={{B1E3A2C4-5D6F-4A7B-8C9D-0E1F2A3B4C5D}
AppName=GH Downloader (GUI)
AppVersion=2.1.0
DefaultDirName={autopf}\GH Downloader GUI
DefaultGroupName=GH Downloader GUI
OutputBaseFilename=GHDownloader-GUI-V2.1.0-Setup
ArchitecturesInstallIn64BitMode=x64compatible
SetupIconFile=icon.ico
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog

[Files]
Source: "dist\GH Downloader GUI\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs

[Icons]
Name: "{autoprograms}\GH Downloader GUI"; Filename: "{app}\GH Downloader GUI.exe"; IconFilename: "icon.ico"
Name: "{autodesktop}\GH Downloader GUI"; Filename: "{app}\GH Downloader GUI.exe"; IconFilename: "icon.ico"

[Run]
Filename: "{app}\GH Downloader GUI.exe"; Flags: postinstall nowait skipifsilent
