[CmdletBinding()]
param(
    [switch]$Clean
)
$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
$Root = (Get-Location).Path
$Gradle = Get-Command gradle -ErrorAction SilentlyContinue
if (-not $Gradle) {
    throw 'Gradle nebyl nalezen. Otevřete složku android v Android Studio, nechte projekt synchronizovat a nainstalujte JDK 17 + Android SDK Platform 35. Poté přidejte Gradle do PATH.'
}
$Jdk = Get-Command java -ErrorAction SilentlyContinue
if (-not $Jdk) { throw 'Java/JDK nebylo nalezeno. Je vyžadován JDK 17.' }
$JavaVersion = & java -version 2>&1 | Out-String
if ($JavaVersion -notmatch 'version "17\.') { Write-Warning 'Doporučen je JDK 17. Ověřte kompatibilitu vašeho Gradle prostředí.' }
$AndroidDir = Join-Path $Root 'android'
Push-Location $AndroidDir
try {
    if ($Clean) { & gradle clean; if ($LASTEXITCODE -ne 0) { throw 'Gradle clean selhal.' } }
    & gradle --no-daemon assembleDebug
    if ($LASTEXITCODE -ne 0) { throw 'Android APK build selhal.' }
} finally {
    Pop-Location
}
$Apk = Join-Path $Root 'android\app\build\outputs\apk\debug\app-debug.apk'
if (-not (Test-Path $Apk)) { throw "APK nebylo nalezeno: $Apk" }
Write-Host "APK build hotov: $Apk" -ForegroundColor Green
