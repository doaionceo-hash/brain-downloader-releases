[Setup]
AppId=BrainDownload.Windows.x64
AppName=BRAIN Download
AppVersion=3.3.2
DefaultDirName={localappdata}\Programs\BRAIN Download
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=../output
OutputBaseFilename=BRAIN-Setup
Compression=lzma2/fast
UninstallDisplayName=BRAIN Download

[Files]
Source: "../stage/*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion
Source: "configure.py"; DestDir: "{app}"; Flags: ignoreversion

[Registry]
Root: HKCU; Subkey: "Software\Google\Chrome\NativeMessagingHosts\com.brain.video"; ValueType: string; ValueName: ""; ValueData: "{app}\native-host.json"
Root: HKCU; Subkey: "Software\Microsoft\Edge\NativeMessagingHosts\com.brain.video"; ValueType: string; ValueName: ""; ValueData: "{app}\native-host.json"
Root: HKCU; Subkey: "Software\CocCoc\Browser\NativeMessagingHosts\com.brain.video"; ValueType: string; ValueName: ""; ValueData: "{app}\native-host.json"
Root: HKCU; Subkey: "Software\Chromium\NativeMessagingHosts\com.brain.video"; ValueType: string; ValueName: ""; ValueData: "{app}\native-host.json"
Root: HKCU; Subkey: "Software\BraveSoftware\Brave-Browser\NativeMessagingHosts\com.brain.video"; ValueType: string; ValueName: ""; ValueData: "{app}\native-host.json"
Root: HKCU; Subkey: "Software\Vivaldi\NativeMessagingHosts\com.brain.video"; ValueType: string; ValueName: ""; ValueData: "{app}\native-host.json"
Root: HKCU; Subkey: "Software\Opera Software\NativeMessagingHosts\com.brain.video"; ValueType: string; ValueName: ""; ValueData: "{app}\native-host.json"
Root: HKCU; Subkey: "Software\Mozilla\NativeMessagingHosts\com.brain.video"; ValueType: string; ValueName: ""; ValueData: "{app}\firefox-host.json"

[UninstallDelete]
Type: files; Name: "{app}\native-host.json"
Type: files; Name: "{app}\firefox-host.json"
Type: filesandordirs; Name: "{app}\BRAIN-Firefox"

[Code]
procedure CurStepChanged(CurStep: TSetupStep);
var Code: Integer;
begin
  if CurStep = ssPostInstall then begin
    if not Exec(ExpandConstant('{app}\runtime\python\python.exe'), '-B "' + ExpandConstant('{app}\configure.py') + '"', ExpandConstant('{app}'), SW_HIDE, ewWaitUntilTerminated, Code) then
      RaiseException('Could not start bundled Python');
    if Code <> 0 then RaiseException('BRAIN host configuration failed');
  end;
end;

procedure RemoveVendor(Vendor, Spec: String);
var Key, Value: String;
begin
  Key := 'Software\' + Vendor + '\NativeMessagingHosts\com.brain.video';
  if RegQueryStringValue(HKCU, Key, '', Value) and (CompareText(Value, ExpandConstant('{app}\') + Spec + '.json') = 0) then begin
    RegDeleteValue(HKCU, Key, '');
    RegDeleteKeyIfEmpty(HKCU, Key);
  end;
end;

procedure CurUninstallStepChanged(Step: TUninstallStep);
begin
  if Step = usUninstall then begin
    RemoveVendor('Google\Chrome','native-host');
    RemoveVendor('Microsoft\Edge','native-host');
    RemoveVendor('CocCoc\Browser','native-host');
    RemoveVendor('Chromium','native-host');
    RemoveVendor('BraveSoftware\Brave-Browser','native-host');
    RemoveVendor('Vivaldi','native-host');
    RemoveVendor('Opera Software','native-host');
    RemoveVendor('Mozilla','firefox-host');
  end;
end;
