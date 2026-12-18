# Honey Honey — portable honeynet

Lokální honeynet pro pozorování automatizovaných SSH/Telnet pokusů. Stejné CLI funguje v Termuxu, Linuxu a PowerShellu 7. Senzorem je Cowrie v Dockeru; výstupy a audit zůstávají lokálně.

> **Bezpečný default:** porty jsou publikovány jen na 127.0.0.1. Projekt nic automaticky nevystavuje do LAN ani internetu. Pro veřejný provoz použijte dedikovaný izolovaný host a samostatné bezpečnostní posouzení.

## Požadavky
- Python 3.10+
- Docker Engine + Docker Compose plugin
- PowerShell 7 na Windows; v Termuxu Python a Docker CLI připojené k dostupnému Docker daemonu

**Poznámka k Androidu:** běžný Termux sám o sobě neposkytuje plnohodnotný Docker Engine. Použijte vzdálený Linux Docker host a nakonfigurujte Docker context/DOCKER_HOST. Nespouštějte honeypot na telefonu bez ověření izolace.

## PowerShell 7
```powershell
git clone https://github.com/creepingfrost/honey-honey.git
cd honey-honey
pwsh -File .\scripts\setup.ps1
python .\honey.py doctor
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
python honey.py up
python honey.py status
python honey.py logs --follow
```

## CLI
| Příkaz | Funkce |
|---|---|
| python honey.py init | Vytvoří lokální konfiguraci a adresáře |
| python honey.py doctor | Kontrola Pythonu, Docker Compose a daemonu |
| python honey.py up | Spustí Cowrie |
| python honey.py down | Zastaví stack |
| python honey.py status | Stav kontejneru |
| python honey.py logs | Výpis logů |
| python honey.py logs --follow | Průběžné logy |
| python honey.py report | Vygeneruje lokální JSON report |
| python honey.py analyze | Lokální souhrn Cowrie událostí |
| python honey.py analyze --ollama | Volitelný souhrn přes lokální Ollama LLM |
| python honey.py config | Bezpečný výpis konfigurace bez tajných hodnot |

## Výstupy
- data/audit/events.jsonl — audit příkazů řídicího CLI.
- reports/ — lokální reporty a analytické souhrny.
- Cowrie používá vlastní Docker volume; data zůstávají zachována i po restartu kontejneru.

## AI bez povinného API billing
Analýza funguje i bez LLM. Volitelná integrace používá lokální Ollama endpoint, nic neposílá do placeného cloudu. Nastavte v .env:
```dotenv
OLLAMA_HOST=http://127.0.0.1:11434
OLLAMA_MODEL=qwen2.5:7b
```
Model stáhněte samostatně přes Ollama. Placené cloudové API není pro běžný provoz potřeba.

## Bezpečnost
- Nezadávejte do honeypotu reálná hesla, klíče ani osobní data.
- Kontejner nemá Docker socket ani přístup k hostitelským souborům mimo svůj datový volume.
- Výchozí bind je loopback; CLI odmítne ne-loopback bind.
- Neprovozujte honeypot na produkční síti ani na zařízení s citlivými daty.
- Logy mohou obsahovat IP adresy a pokusy o přihlášení. Omezte přístup a nastavte retenční politiku.
- Před veřejným nasazením proveďte samostatné review firewallu, izolace a pravidel poskytovatele.

## Licence
MIT.
