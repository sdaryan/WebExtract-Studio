param([string]$Dist = "$PSScriptRoot\..\dist", [string]$AppDir)
$ErrorActionPreference = 'Stop'
$prefix = 'WebExtract-Studio-1.0.0-Windows-x64-'
$names = @("${prefix}Portable.zip", "${prefix}Setup.exe")
$lines = @(Get-Content -LiteralPath (Join-Path $Dist 'checksums.sha256'))
if ($lines.Count -ne 2) { throw 'Expected exactly two checksums' }
foreach ($name in $names) {
    $file = Get-Item -LiteralPath (Join-Path $Dist $name)
    $hash = (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash
    if ($lines -notcontains "$hash  $name") { throw "Mismatch: $name" }
    Write-Output "$($file.FullName) $($file.Length) $hash"
}
if ($AppDir) {
    $exe = Join-Path $AppDir 'WebExtractStudio.exe'
    foreach ($line in Get-Content -LiteralPath (Join-Path $AppDir 'manifest.sha256') -Encoding UTF8) {
        if ($line -notmatch '^([0-9a-f]{64})  (.+)$') { throw 'Bad manifest' }
        $target = Join-Path $AppDir $Matches[2]
        if ((Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash -ne $Matches[1]) { throw "Bad file: $target" }
    }
    $out = Join-Path $env:TEMP ('WebExtract-' + [guid]::NewGuid().ToString('N'))
    $p = Start-Process -FilePath $exe -ArgumentList @('--smoke', ('"'+$out+'"')) -Wait -PassThru
    if ($p.ExitCode -ne 0) { throw "Smoke failed: $($p.ExitCode)" }
    $summary = Get-Content -LiteralPath "$out\summary.json" -Raw | ConvertFrom-Json
    if ($summary.state -ne 'completed' -or $summary.new -ne 3 -or $summary.pages -ne 2) { throw 'Demo mismatch' }
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $book = [IO.Compression.ZipFile]::OpenRead("$out\records.xlsx")
    try {
        if (!$book.GetEntry('xl/worksheets/sheet1.xml')) { throw 'No worksheet' }
    } finally { $book.Dispose() }
    Write-Output "Smoke passed. Inspect: $out\records.xlsx"
}
