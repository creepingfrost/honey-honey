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
$BuildPython = Join-Path $Root '.build-venv\Scripts\python.exe'
if (-not (Test-Path $BuildPython)) {
    & python -m venv .build-venv
    if ($LASTEXITCODE -ne 0) { throw 'Vytvoření izolovaného build prostředí selhalo.' }
}
& $BuildPython -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { throw 'Aktualizace pip selhala.' }
& $BuildPython -m pip install -r .\packaging\windows\requirements-build.txt
if ($LASTEXITCODE -ne 0) { throw 'Instalace PyInstalleru selhala.' }
# Pokus o přednačtení veřejných feedů do portable balíčku. Síťová chyba build nezastaví.
& python .\\news_feed.py sync
if ($LASTEXITCODE -ne 0) { Write-Warning 'Cyber News feed se nepodařilo synchronizovat; aplikace poběží s dostupnými lokálními daty.' }
& python .\\intel_feed.py sync
if ($LASTEXITCODE -ne 0) { Write-Warning 'CISA KEV/EPSS feed se nepodařilo synchronizovat; aplikace poběží s dostupnými lokálními daty.' }
& $BuildPython -m PyInstaller --noconfirm --clean --onedir --name HoneyHoney --console --add-data "ui;ui" --add-data "data;data" desktop_launcher.py
if ($LASTEXITCODE -ne 0) { throw 'PyInstaller build selhal.' }
$Exe = Join-Path $Root 'dist\HoneyHoney\HoneyHoney.exe'
if (-not (Test-Path $Exe)) { throw "Výstupní EXE nebyl nalezen: $Exe" }
# Vytvoř zástupce na skutečné ploše uživatele (včetně přesměrované/OneDrive plochy).
$Desktop = [Environment]::GetFolderPath('Desktop')
if ([string]::IsNullOrWhiteSpace($Desktop) -or -not (Test-Path $Desktop)) {
    Write-Warning 'Cestu k ploše se nepodařilo zjistit; zástupce nebyl vytvořen.'
} else {
    $ShortcutPath = Join-Path $Desktop 'Honey Honey.lnk'
    $Shell = New-Object -ComObject WScript.Shell
    $Shortcut = $Shell.CreateShortcut($ShortcutPath)
    $Shortcut.TargetPath = $Exe
    $Shortcut.WorkingDirectory = Split-Path $Exe -Parent
    $Shortcut.Description = 'Spustí lokální Honey Honey Cybersecurity Workstation'
    $Shortcut.IconLocation = "$Exe,0"
    $Shortcut.Save()
    Write-Host "Zástupce na ploše vytvořen: $ShortcutPath" -ForegroundColor Green
}
Write-Host ''
Write-Host "Build hotov: $Exe" -ForegroundColor Green
Write-Host 'Na ploše najdeš ikonu Honey Honey. Pro přenos kopíruj celou složku dist\HoneyHoney.'
