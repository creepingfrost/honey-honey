# Honey Honey — Android testovací APK

Toto je Android WebView companion pro ruční testování současného frontendového rozhraní. Obsahuje lokálně zabalený HTML frontend; nehostuje Python API ani Docker/Cowrie runtime. Funkce vyžadující `/api/*` proto v tomto APK nemusí být dostupné a UI může zobrazovat demo/offline stav.

## Požadavky
- Android Studio nebo Android SDK.
- JDK 17.
- Android SDK Platform 35 a Build Tools.
- Gradle 8.9+ (Android Studio umí projekt otevřít a synchronizovat).

## Build
Z kořene repozitáře spusťte PowerShell:
```powershell
.\scripts\build-android.ps1
```
Výstup:
`android\app\build\outputs\apk\debug\app-debug.apk`

## Ruční instalace
Přeneste APK do telefonu, povolte instalaci pro použitou správce souborů a nainstalujte. Debug APK je určen pouze pro testování, není podepsaný produkčním release klíčem.

## Omezení
- Jde o frontendový companion, ne plnohodnotný port Python backendu.
- Neobsahuje Docker ani Cowrie.
- Nepřidává Android oprávnění k poloze, fotoaparátu ani síti.
- Před distribucí mimo testovací skupinu je nutné doplnit backendovou strategii, privacy review a release signing.
