[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
foreach ($cmd in @('python','docker')) {
    if (-not (Get-Command $cmd -ErrorAction SilentlyContinue)) { throw "$cmd nebyl nalezen; nainstalujte jej a přidejte do PATH." }
}
$ver = & python -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')"
if ($LASTEXITCODE -ne 0) { throw 'Nelze zjistit verzi Pythonu.' }
$v = $ver.Split('.')
if ([int]$v[0] -lt 3 -or ([int]$v[0] -eq 3 -and [int]$v[1] -lt 10)) { throw "Vyžadován Python 3.10+, nalezen $ver." }
if (-not (Test-Path '.env')) { Copy-Item '.env.example' '.env' }
New-Item -ItemType Directory -Force -Path 'data/audit','reports' | Out-Null
& python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Instalace Python závislostí selhala.' }
Write-Host 'Setup hotov. Spusťte: python .\honey.py doctor' -ForegroundColor Green
