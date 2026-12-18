# HONEY HONEY — architektura vlastních nástrojů

## Produktový směr

HONEY HONEY se rozvíjí z ovládacího panelu honeynetu na modulární bezpečnostní workstation. Vlastní nástroje mají být první třídou platformy: jednotné UI, oprávnění, konfigurace, běh úloh, audit, export výsledků a napojení na analytické agenty.

Cílové prostředí:
- Desktop: Windows, Linux a macOS.
- Android: samostatná mobilní vrstva; Termux může hostovat CLI a orchestrace, ale neposkytuje automaticky přístup k Wi-Fi monitor mode.
- Offline-first: základní nástroje a lokální analýza bez povinného cloudového API.

## První vlastní modul: Wireless Lab

Wireless Lab bude oddělený modul pro inventarizaci a bezpečnostní audit Wi-Fi sítí, které uživatel vlastní nebo má výslovné oprávnění testovat.

### Fáze 1 — Wi-Fi Recon (pasivní průzkum)
- Zjištění dostupných rozhraní a jejich schopností.
- Přehled viditelných AP: SSID/BSSID, kanál, pásmo, šířka kanálu a síla signálu, pokud je OS poskytne.
- Přehled rušení a obsazenosti kanálů, pokud jsou dostupná měření.
- Historie pozorování a export JSON/CSV.
- Žádné automatické připojování, deauth, spoofing ani aktivní zásahy do cizích sítí.

### Fáze 2 — Wireless Security Audit
- Kontrola bezpečnostního režimu a rizikové konfigurace z dostupných metadat.
- Kontrolní seznam WPA2/WPA3, WPS, slabých nebo zastaralých nastavení.
- Offline audit vlastního exportovaného záznamu/handshake pouze v autorizovaném labu; před spuštěním vyžadovat potvrzení rozsahu a zaznamenat auditní událost.
- Výstup musí rozlišovat pozorovaná fakta, odhady a nedostupná data.

### Fáze 3 — Android Companion
- Android UI pro skenování přes veřejná Android API, zobrazení výsledků a bezpečný export.
- Jasné vysvětlení oprávnění a systémových limitů skenování.
- Rozšířené funkce pouze pokud je podporuje konkrétní zařízení, ovladač a kernel; root/monitor mode nikdy nepředpokládat.
- Oddělit Android app vrstvu od Termux CLI. Termux není ekvivalent plnohodnotného Linuxu s libovolným přístupem k rádiovému rozhraní.

## Architektura nástroje

Každý modul implementuje stejný kontrakt:

1. **Manifest** — ID, název, verze, platformy, oprávnění, riziková úroveň a požadované capability.
2. **Capability probe** — nejprve detekuje dostupné OS API, rozhraní a oprávnění; nesmí předstírat podporu.
3. **Input schema** — validované parametry s bezpečnými výchozími hodnotami.
4. **Runner** — izolované spuštění s timeoutem, limity výstupu a možností přerušení.
5. **Result schema** — normalizovaný výsledek nezávislý na platformě.
6. **Audit trail** — kdo, kdy, na jakém zařízení, s jakým rozsahem a jakým výsledkem úlohu spustil.
7. **Presentation** — jednotný panel s průběhem, logy, výsledky a exportem.
8. **AI adapter** — AI smí interpretovat výsledky; nesmí sama rozšiřovat rozsah testu ani spouštět aktivní akce bez potvrzení.

### Návrh struktury

```text
honey-honey/
  tools/
    registry/
      manifest.schema.json
      loader.py
    wireless/
      manifest.json
      capability.py
      recon/
      audit/
      adapters/
        windows.py
        linux.py
        android.py
      tests/
  core/
    runner.py
    permissions.py
    audit.py
    results.py
  ui/
    index.html
```

Jde o cílovou strukturu, ne o tvrzení, že tyto moduly už existují.

## Bezpečnostní pravidla

- Rozsah testu je vždy explicitní a viditelný.
- Pasivní průzkum je výchozí režim.
- Aktivní testy vyžadují potvrzení oprávnění a cílového rozsahu.
- Žádné automatické deauthentication, rušení komunikace, obcházení přístupu nebo útoky na cizí sítě.
- Žádné ukládání Wi-Fi hesel do logů, reportů nebo telemetrie.
- Citlivé artefakty jsou lokální, s omezenými oprávněními a retenční politikou.
- AI pracuje s minimalizovanými metadaty; surové citlivé artefakty se neposílají do cloudu.

## Realistická omezení Androidu

Android omezuje četnost a dostupnost Wi-Fi scanů, vyžaduje systémová oprávnění a podle verze systému může vyžadovat zapnuté služby určování polohy. Přístup k monitor mode a nízkoúrovňovým rámcům závisí na konkrétním čipsetu, ovladači, kernelu a často rootu. Produkt proto musí zobrazovat capability report pro konkrétní zařízení, ne slibovat univerzální „Wi-Fi cracking“ jedním tlačítkem.

## Milníky

1. Stabilizovat UI shell a registr modulů.
2. Přidat capability probe a jednotný runner.
3. Implementovat pasivní Wi-Fi inventory pro desktop.
4. Přidat Android companion s podporovanými systémovými API.
5. Přidat offline audit vlastních labových artefaktů.
6. Integrovat výsledky do Reporting Studio a AI analytika.

## Stav

Tento dokument stanovuje produktový a technický návrh. Wireless Recon ani auditní engine zatím nejsou implementované.