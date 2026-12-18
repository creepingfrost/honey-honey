# 🧪 Build & Manual Test — Honey Honey

Tento návod popisuje testovací balíčky pro současnou Cybersecurity Workstation.

## Windows EXE

Požadavky: Windows 10/11, Python 3.10+ a PowerShell 7 (skript může běžet i v Windows PowerShell 5.1).

V kořeni repozitáře:
```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\build-windows.ps1
.\dist\HoneyHoney\HoneyHoney.exe
```

PyInstaller vytvoří portable adresář `dist\HoneyHoney\`. Distribuujte celou složku, nikoli pouze EXE. Aplikace otevře lokální UI na `http://127.0.0.1:8765/`. Server naslouchá pouze na loopback.

## Android APK

Požadavky: Android Studio, JDK 17, Android SDK Platform 35 a Gradle 8.9+.

1. Otevřete složku `android` v Android Studio.
2. Proveďte Gradle Sync a nechte stáhnout Android Gradle Plugin.
3. V kořeni repozitáře spusťte:
```powershell
.\scripts\build-android.ps1
```
4. APK najdete v `android\app\build\outputs\apk\debug\app-debug.apk`.

APK je zatím frontendový WebView companion s HTML zabaleným přímo v aplikaci. Není v něm Python backend, Docker ani Cowrie. Části UI závislé na lokálním API mohou zůstat v offline/demo stavu. Pro plnohodnotný Android backend bude potřeba samostatná architektonická etapa.

## Ruční testovací checklist

- [ ] Aplikace se spustí bez pádu.
- [ ] Hlavní navigace funguje.
- [ ] Rozložení je použitelné na rozlišení telefonu.
- [ ] Filtry a lokální interakce fungují.
- [ ] Demo data jsou označena.
- [ ] API status odpovídá skutečné dostupnosti.
- [ ] Zavření aplikace korektně ukončí desktopový server.
- [ ] Aplikace nevystavuje lokální službu do LAN/internetu.

## Stav ověření

Build skripty jsou připravené v repozitáři. Výsledné EXE/APK je nutné sestavit na odpovídajícím Windows/Android build hostiteli. Dokud není sestavení a instalace reálně provedena, nesmí být balíček označen jako ověřený.
