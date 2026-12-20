param([string]$Installer = 'release/VinylStudio-Setup-v1.1.0-x64.exe', [switch]$Upgrade)
$ErrorActionPreference = 'Stop'
Set-Location (Resolve-Path (Join-Path $PSScriptRoot '..\..'))
$registration = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\{BD773150-B88F-44D5-A673-FC0929C62E49}_is1'
if (Test-Path $registration) { throw 'Use a test account without an existing Vinyl Studio installation' }
$startShortcut = Join-Path ([Environment]::GetFolderPath('Programs')) 'Vinyl Studio\Vinyl Studio.lnk'
$desktopShortcut = Join-Path ([Environment]::GetFolderPath('DesktopDirectory')) 'Vinyl Studio.lnk'
if ((Test-Path $startShortcut) -or (Test-Path $desktopShortcut)) { throw 'Existing Vinyl Studio shortcut found' }
$testRoot = Join-Path (Resolve-Path release) ('install-test-' + [guid]::NewGuid().ToString('N'))
$appDir = Join-Path $testRoot 'Vinyl Studio'
New-Item -ItemType Directory -Force $testRoot | Out-Null
$installLog = Join-Path $testRoot 'install.log'
if ($Upgrade) {
    $previous = Resolve-Path 'release/VinylStudio-Setup-v1.0.0-x64.exe'
    if ((Get-FileHash $previous -Algorithm SHA256).Hash -ne '5d2179a3a87a325ab5ab05b51f6bb9cdd49c990252b4e3863b669db4b27dfa08') { throw 'Unexpected v1.0.0 installer' }
    $old = Start-Process -FilePath $previous -ArgumentList '/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART',('/DIR="' + $appDir + '"') -WindowStyle Hidden -Wait -PassThru
    if ($old.ExitCode -ne 0 -or (Get-ItemProperty $registration).DisplayVersion -ne '1.0.0') { throw 'Previous version installation failed' }
}
$p = Start-Process -FilePath (Resolve-Path $Installer) -ArgumentList '/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART','/TASKS=desktopicon',('/DIR="' + $appDir + '"'),('/LOG="' + $installLog + '"') -WindowStyle Hidden -Wait -PassThru
if ($p.ExitCode -ne 0) { throw "Installer exit $($p.ExitCode)" }
$exe = Join-Path $appDir 'VinylStudio.exe'
if (!(Test-Path $exe)) { throw 'Installed executable missing' }
if ((Get-Item $exe).VersionInfo.ProductVersion -ne '1.1.0' -or (Get-ItemProperty $registration).DisplayVersion -ne '1.1.0') { throw 'Incorrect installed version' }
if (!(Test-Path $startShortcut) -or !(Test-Path $desktopShortcut) -or !(Test-Path $registration)) { throw 'Shortcut or uninstall registration missing' }
$report = Join-Path $testRoot 'installed-smoke.json'
$savedPath = $env:PATH
try {
    # Remove Python and development tools from PATH for the installed smoke test.
    $env:PATH = "$env:SystemRoot\System32;$env:SystemRoot"
    $p = Start-Process -FilePath $exe -WorkingDirectory $env:TEMP -ArgumentList '--self-test',('"' + $report + '"') -WindowStyle Hidden -Wait -PassThru
} finally { $env:PATH = $savedPath }
if ($p.ExitCode -ne 0 -or (Get-Content $report -Raw | ConvertFrom-Json).status -ne 'passed') { throw "Installed smoke failed; retained $appDir" }
$uninstaller = Join-Path $appDir 'unins000.exe'
$p = Start-Process -FilePath $uninstaller -ArgumentList '/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART' -WindowStyle Hidden -Wait -PassThru
if ($p.ExitCode -ne 0 -or (Test-Path $exe)) { throw 'Uninstall failed' }
if ((Test-Path $startShortcut) -or (Test-Path $desktopShortcut) -or (Test-Path $registration)) { throw 'Uninstall left shortcuts or registration' }
$result = if ($Upgrade) { 'release/upgrade-validation.json' } else { 'release/install-validation.json' }
@{status='passed'; version='1.1.0'; upgrade=$Upgrade.IsPresent; installExit=0; uninstallExit=0; executableRemoved=$true; shortcutsAndRegistrationVerified=$true; pythonRemovedFromPath=$true; evidence=$testRoot} | ConvertTo-Json | Set-Content $result
