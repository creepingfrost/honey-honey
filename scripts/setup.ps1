[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')

$python = Get-Command 'python' -ErrorAction SilentlyContinue
if (-not $python) { throw 'Python nebyl nalezen. Nainstalujte Python 3.10+ a přidejte jej do PATH.' }
$docker = Get-Command 'docker' -ErrorAction SilentlyContinue
if (-not $docker) { throw 'Docker CLI nebylo nalezeno. Nainstalujte Docker Desktop nebo Docker Engine.' }

$version = & python -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')"
if ($LASTEXITCODE -ne 0) { throw 'Nelze zjistit verzi Pythonu.' }
$parts = $version.Split('.')
if ([int]$parts[0] -lt 3 -or ([int]$parts[0] -eq 3 -and [int]$parts[1] -lt 10)) {
    throw "Vyžadován Python 3.10+, nalezen $version."
}

if (-not (Test-Path '.env')) { Copy-Item '.env.example' '.env' }
New-Item -ItemType Directory -Force -Path 'data/audit','reports' | Out-Null
& python -m py_compile .\honey.py
if ($LASTEXITCODE -ne 0) { throw 'Kontrola syntaxe honey.py selhala.' }
Write-Host 'Setup hotov. Nebyly instalovány žádné pip balíčky.' -ForegroundColor Green
Write-Host 'Další krok: python .\honey.py doctor'
