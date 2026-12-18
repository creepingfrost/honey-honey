# Honey Honey — portable honeynet

Lokální honeynet pro sledování SSH/Telnet interakcí pomocí Cowrie. Řídicí CLI je napsané v Pythonu a funguje v PowerShellu 7, Linuxu i Termuxu. Výchozí nastavení je záměrně lokální a bezpečné.

> **Důležité:** výchozí bind je pouze `127.0.0.1`, takže senzor není dosažitelný z internetu. Veřejné nasazení není součástí této bezpečné výchozí konfigurace. Neprovozujte honeypot na produkčním stroji nebo síti.

## Požadavky
- Python 3.10+
- Docker Engine + Docker Compose plugin
- PowerShell 7 na Windows
- Termux: Python a Docker CLI připojené k dostupnému Docker daemonu

Běžný Termux neposkytuje plnohodnotný Docker Engine. Pro Android použijte vzdálený izolovaný Linux Docker host a nakonfigurujte Docker context nebo `DOCKER_HOST`. Telefon může ovládat vzdálený host, ale kontejnery běží na něm.

## PowerShell 7
```powershell
git clone https://github.com/creepingfrost/honey-honey.git
cd honey-honey
pwsh -File .\scripts\setup.ps1
python .\honey.py doctor
python .\honey.py init
python .\honey.py up
python .\honey.py status
python .\honey.py logs --follow
```

## Termux
```bash
pkg update && pkg install -y git python
git clone https://github.com/creepingfrost/honey-honey.git
cd honey-honey
bash scripts/termux-setup.sh
python honey.py doctor
python honey.py init
python honey.py up
python honey.py status
python honey.py logs --follow
```

## CLI
| Příkaz | Funkce |
|---|---|
| `python honey.py doctor` | Kontrola Pythonu, Docker Compose, daemonu a loopback bindu |
| `python honey.py init` | Vytvoří lokální konfiguraci a adresáře |
| `python honey.py up` | Spustí Cowrie |
| `python honey.py down` | Zastaví stack |
| `python honey.py status` | Stav kontejneru |
| `python honey.py logs --follow` | Průběžné logy |
| `python honey.py analyze` | Lokální souhrn Cowrie událostí |
| `python honey.py analyze --ollama` | Souhrn pomocí lokální Ollama |
| `python honey.py report` | Export CLI auditu do JSON |
| `python honey.py config` | Bezpečný výpis vybraných nastavení |

## Behaviorální detekce Cowrie

Příkaz `python honey.py analyze` nyní přidává deterministické signály pro neúspěšná přihlášení, interaktivní shell a vybrané vzory zjišťování systému, souborů, procesů a síťových nástrojů. Signály mají orientační mapování na MITRE ATT&CK a obsahují výslovné limity. Cowrie je emulovaný systém: přijaté přihlášení není důkazem kompromitace hostitele. Pravidla jsou heuristická a vyžadují ověření analytikem.

## Lokální webová aplikace a API

Spuštění rozhraní a read-only API pouze na loopback:
```bash
python news_feed.py sync
python intel_feed.py sync
python server.py
```
Otevřete `http://127.0.0.1:8765/`. API endpointy: `/api/health`, `/api/news`, `/api/intel`. Server naslouchá pouze na `127.0.0.1`; nevystavujte jej reverzní proxy ani veřejné síti bez samostatného bezpečnostního návrhu. UI se při běhu přes lokální server pokusí načíst synchronizované zprávy a KEV záznamy; při otevření HTML přímo ze souboru zůstává v demo režimu.

## Výstupy
- `data/audit/events.jsonl` — audit příkazů řídicího CLI.
- `reports/analysis-*.json` — souhrny Cowrie telemetrie.
- `reports/audit-*.json` — export auditní historie.
- Cowrie události jsou v pojmenovaném Docker volume `cowrie-data`; příkaz `analyze` je bezpečně kopíruje do lokálního cache `data/cowrie-logs/` přes Docker API (bez shellu v kontejneru).

## Lokální AI bez API billing
Analýza funguje i bez LLM. Runtime nepoužívá žádné externí Python balíčky; instalace neprovádí pip download. Volitelná integrace používá lokální Ollama endpoint:
```dotenv
OLLAMA_HOST=http://127.0.0.1:11434
OLLAMA_MODEL=qwen2.5:7b
```
Model stáhněte samostatně přes Ollama. Placené cloudové API není potřeba.

## Testy
```bash
python -m unittest discover -s tests -v
python -m py_compile honey.py
```

## Bezpečnostní model
- Výchozí bind je loopback; CLI odmítne ne-loopback bind.
- Docker síť je interní a kontejner nemá běžný odchozí přístup do internetu.
- Kontejner nemá Docker socket ani mount hostitelského root filesystemu.
- Root filesystem kontejneru je read-only; zapisovat lze do Cowrie volume a do tmpfs.
- Limity kontejneru: 512 MiB RAM, 1 CPU a 128 procesů.
- Logy mohou obsahovat IP adresy, uživatelská jména a vstupy. Chraňte je jako potenciálně osobní údaje.
- Nepoužívejte skutečná hesla, klíče ani osobní data.
- Před jakýmkoli veřejným nasazením proveďte samostatný bezpečnostní návrh, firewall review a ověření izolace.

## Cyber News – první živý RSS zdroj

Read-only sběr oficiálních CISA advisories je dostupný v `news_feed.py`. Položky se ukládají do lokálního `data/intel/cyber-news.json`, deduplikují podle GUID a obsahují zdroj, datum, původní odkaz a stav ověření. CISA publikace je označena jako `source_published`, nikoli automaticky jako potvrzený kybernetický incident.

```bash
python news_feed.py sync
python news_feed.py status
python news_feed.py search ransomware
```

Neznámé lokality zůstávají prázdné – systém si nevymýšlí souřadnice ani polohu útočníka. Aktuálně je připojen jeden oficiální zdroj; další redakční zdroje, korelace incidentů a propojení s UI jsou další fáze.

## Živá obranná CVE intelligence

První read-only ingest je dostupný v `intel_feed.py`. Synchronizuje oficiální katalog CISA KEV a pro uvedená CVE dohledává EPSS od FIRST. Stahují se pouze strukturovaná metadata; PoC ani exploit kód se nestahuje ani nespouští.

```bash
python intel_feed.py sync
python intel_feed.py status
python intel_feed.py search "remote code"
python -m unittest discover -s tests -v
```

Výstup se ukládá lokálně do `data/intel/vulnerabilities.json` (adresář data je ignorovaný Gitem). EPSS může být pro některé CVE nedostupné. Katalog KEV není úplným seznamem všech zranitelností ani všech aktivních útoků. Česká pole jsou záměrně označena jako nepřeložená, dokud neproběhne odborná lokalizace a kontrola. Modul zatím není napojený na UI ani na automatické plánování synchronizace.

## Cyber News na planetární observatoři

Planetární observatoř má samostatnou zpravodajskou vrstvu kybernetických incidentů: odlišné značky na globu, výběr bodu a redakční kartu se shrnutím, typem incidentu a stavem ověření. Aktuální položky jsou výhradně fiktivní UI ukázky; živé zpravodajské feedy a ověřování zdrojů zatím nejsou připojené. Geografický bod označuje pouze přibližnou lokalitu reportovaného incidentu, nikdy automaticky polohu útočníka.

## Exploit Intelligence & Defense Center

České znalostní centrum pro zranitelnosti, exploit intelligence, ATT&CK, detekce a mitigace. Architektura ingestu, provenance, českých překladů a obranné prioritizace je v [docs/EXPLOIT-INTELLIGENCE-ARCHITECTURE.md](docs/EXPLOIT-INTELLIGENCE-ARCHITECTURE.md). UI obsahuje pouze metodické demo karty; živé zdroje a ochranný backend zatím nejsou připojené.

## Planetární observatoř

UI obsahuje interaktivní planetární pohled s rotací, přiblížením, výběrem geografických bodů, filtrováním a vyhledáváním událostí. Aktuální body jsou syntetická demo data. Přesná poloha fyzického zařízení není z IP adresy dostupná; budoucí GeoIP enrichment bude zobrazovat pouze přibližný geografický kontext a bude označovat zdroj i přesnost.

## Zabezpečení hostitele a honeynetu

Bezpečnostní model, Windows auditní skript a požadavky pro izolovaný veřejný senzor jsou v [docs/HOST-SECURITY-BASELINE.md](docs/HOST-SECURITY-BASELINE.md). Audit Windows spustíte přes `pwsh -NoProfile -File .\\scripts\\windows-security-audit.ps1`; volitelné změny vyžadují `-ApplySafeBaseline` a administrátorská oprávnění. Výchozí audit nic nemění.

## Vlastní bezpečnostní nástroje

Projekt se rozvíjí směrem k modulární bezpečnostní workstation. Produktový návrh registru nástrojů, platformních adaptérů a modulu Wireless Lab je v [`docs/TOOLING-ARCHITECTURE.md`](docs/TOOLING-ARCHITECTURE.md). Wireless Lab je zatím návrh a položka v UI preview, nikoli hotový skener.

## Licence
MIT.


## Testovací desktop build a Android companion

Návod pro vytvoření portable Windows balíčku a testovacího Android APK je v [docs/BUILD-AND-MANUAL-TEST.md](docs/BUILD-AND-MANUAL-TEST.md).

- Windows: `powershell -ExecutionPolicy Bypass -File .\\scripts\\build-windows.ps1` — výstup v `dist/HoneyHoney/`.
- Android: otevřete `android/` v Android Studio, proveďte Gradle Sync a použijte **Build > Build Bundle(s) / APK(s) > Build APK(s)**. Alternativně spusťte `.\\scripts\\build-android.ps1`, pokud je Gradle 8.9+ v PATH.

Android APK je zatím frontendový WebView companion pro ruční UI testování; Python API, Docker a Cowrie v něm neběží. Build artefakty nejsou commitovány do repozitáře.
