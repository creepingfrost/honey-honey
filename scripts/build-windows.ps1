[CmdletBinding()]
param(
    [switch]$Clean
)
$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
$Root = (Get-Location).Path
$Python = Get-Command python -ErrorAction SilentlyContinue
if (-not $Python) { throw 'Python 3.10+ nebyl nalezen v PATH.' }
$Version = & python -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')"
$Parts = $Version.Split('.')
if ([int]$Parts[0] -lt 3 -or ([int]$Parts[0] -eq 3 -and [int]$Parts[1] -lt 10)) { throw "Vyžadován Python 3.10+, nalezen $Version." }
if ($Clean) {
    Remove-Item -Recurse -Force build,dist -ErrorAction SilentlyContinue
    Remove-Item -Force HoneyHoney.spec -ErrorAction SilentlyContinue
}
& python -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { throw 'Aktualizace pip selhala.' }
& python -m pip install -r .\packaging\windows\requirements-build.txt
if ($LASTEXITCODE -ne 0) { throw 'Instalace PyInstalleru selhala.' }
& python -m PyInstaller --noconfirm --clean --onedir --name HoneyHoney --console --add-data "ui;ui" --add-data "data;data" desktop_launcher.py
if ($LASTEXITCODE -ne 0) { throw 'PyInstaller build selhal.' }
$Exe = Join-Path $Root 'dist\HoneyHoney\HoneyHoney.exe'
if (-not (Test-Path $Exe)) { throw "Výstupní EXE nebyl nalezen: $Exe" }
Write-Host ''
Write-Host "Build hotov: $Exe" -ForegroundColor Green
Write-Host 'Spusťte EXE a otevře se lokální rozhraní v prohlížeči.'
Write-Host 'Balíček je v dist\HoneyHoney. Pro distribuci zabalte celou složku, ne samotné EXE.'
