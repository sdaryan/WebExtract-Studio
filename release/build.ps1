param([Parameter(Mandatory=$true)][string]$Iscc)
$ErrorActionPreference = 'Stop'
if ($env:OS -ne 'Windows_NT') { throw 'Build on Windows 11 x64' }
$compiler = Get-Item -LiteralPath $Iscc
if ($compiler.VersionInfo.FileVersion -notmatch '^6\.4\.3(\.|$)') { throw 'Inno Setup 6.4.3 required' }
$work = Join-Path $env:TEMP ('wes-' + [guid]::NewGuid().ToString('N').Substring(0,8))
New-Item -ItemType Directory $work | Out-Null
Push-Location "$PSScriptRoot\.."
try {
    py -3.11-64 -I -m venv "$work\env"
    if ($LASTEXITCODE) { throw 'CPython 3.11.9 x64 required' }
    $python = "$work\env\Scripts\python.exe"
    & $python -I -m pip install --isolated --only-binary=:all: -r release/windows.lock
    if ($LASTEXITCODE) { throw 'dependency install failed' }
    & $python -I -m pip check
    if ($LASTEXITCODE) { throw 'dependency mismatch' }
    & $python -E -s release/build.py $work $compiler.FullName
    if ($LASTEXITCODE) { throw 'Build or verification failed' }
} finally {
    Pop-Location
    Remove-Item -LiteralPath $work -Recurse -Force
}
