# Installs the built package and tries the launcher in real WSL 2 on Windows.
# Usage: test/launcher.ps1 <folder with the .cer and .msixbundle>
# Meant for CI: it trusts the package's certificate on this machine.
param([Parameter(Mandatory)][string]$Folder)

$ErrorActionPreference = 'Stop'
$env:WSL_UTF8 = 1
$name = 'Arch'
$launcher = "$env:LOCALAPPDATA\Microsoft\WindowsApps\arch.exe"
$failed = $false

# Runs a command through the launcher and looks for a line in what it prints.
function Test-Launcher([string]$Description, [string[]]$Arguments, [string]$Expected) {
    $output = & $launcher @Arguments 2>&1 | Out-String
    if ($LASTEXITCODE -eq 0 -and $output -match $Expected) { Write-Host "ok    $Description" }
    else { Write-Host "FAIL  $Description (exit code $LASTEXITCODE)`n$output"; $script:failed = $true }
}

$certificate = Get-ChildItem $Folder -Recurse -Filter *.cer | Select-Object -First 1
$package = Get-ChildItem $Folder -Recurse -Filter *.msixbundle | Select-Object -First 1
Import-Certificate -FilePath $certificate.FullName -CertStoreLocation Cert:\LocalMachine\TrustedPeople | Out-Null
Add-AppxPackage -Path $package.FullName

try {
    Test-Launcher 'the launcher installs the distribution' @('install', '--root') 'Installation successful'
    Test-Launcher 'it runs the right distribution' @('run', 'cat /etc/os-release') '(?m)^ID=arch\r?$'
    Test-Launcher 'the network works right after installing' @('run', 'getent hosts github.com') 'github\.com'
    # The launcher asks for a name and password on a console, which CI does not have.
    wsl -d $name -u root -- useradd -m tester
    & $launcher config --default-user tester
    Test-Launcher 'it can change the default user' @('run', 'id -un') '(?m)^tester\r?$'
} finally {
    wsl --unregister $name
}
if ($failed) { throw 'Some checks failed' }
Write-Host 'All checks passed'
