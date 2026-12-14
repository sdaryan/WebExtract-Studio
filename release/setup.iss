[Setup]
AppId=WebExtractStudio
AppName=WebExtract Studio
AppVersion=1.0.0
VersionInfoVersion=1.0.0.0
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
DefaultDirName={localappdata}\Programs\WebExtractStudio
DisableDirPage=yes
UsePreviousAppDir=no
PrivilegesRequired=lowest
UninstallDisplayIcon={app}\WebExtractStudio.exe
OutputBaseFilename=WebExtract-Studio-1.0.0-Windows-x64-Setup
Compression=lzma2/fast
SolidCompression=yes

[Files]
#include "payload.iss"

[Icons]
Name: "{userprograms}\WebExtract Studio"; Filename: "{app}\WebExtractStudio.exe"
Name: "{userdesktop}\WebExtract Studio"; Filename: "{app}\WebExtractStudio.exe"

[Code]
procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var Data: String;
begin
  if (CurUninstallStep = usPostUninstall) and not UninstallSilent then
  begin
    Data := ExpandConstant('{localappdata}\WebExtractStudio');
    if DirExists(Data) then
      if MsgBox('Permanently delete ALL projects, history and results shared with the portable app?' + #13#10 + Data,
        mbConfirmation, MB_YESNO or MB_DEFBUTTON2) = IDYES then
        if not DelTree(Data, True, True, True) then
          MsgBox('Some data could not be removed.', mbError, MB_OK);
  end;
end;
