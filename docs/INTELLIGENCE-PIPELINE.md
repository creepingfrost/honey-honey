# Provozní návrh: Cyber News a Exploit Intelligence

## Rozsah první iterace

První implementovaný ingest je záměrně read-only a sbírá pouze strukturovaná metadata z oficiálních zdrojů:

- CISA Known Exploited Vulnerabilities (KEV): potvrzené zneužívané CVE podle katalogu CISA.
- FIRST EPSS: skóre a percentil pro odhad pravděpodobnosti zneužití CVE v horizontu 30 dnů.

CLI:
```bash
python intel_feed.py sync
python intel_feed.py status
python intel_feed.py search "vendor product"
```

Lokální snapshot: `data/intel/vulnerabilities.json`. Soubor obsahuje zdroje, čas synchronizace, CVE metadata, EPSS a oddělené pole pro českou lokalizaci.

## Další zdroje v pořadí

1. NVD API – CVSS, CPE a reference; respektovat limity API a případný API klíč.
2. OSV a GitHub Advisory Database – open-source ekosystémy.
3. MITRE ATT&CK STIX – techniky, mitigace a detekční kontext.
4. CERT/CSIRT a vendor advisories – primární informace o konkrétních produktech.
5. Ověřené bezpečnostní redakce – kybernetické incidenty a aktualizace.

Každý zdroj musí mít vlastní adaptér, schéma validace, limity velikosti, timeout, provenance a testy. Zprávy z médií nejsou automaticky potvrzené incidenty.

## Redakční workflow

- Nová zpráva dostane stav `unverified`.
- Záznam se propojí s původním článkem/advisory, datem publikace a autorem.
- Další nezávislý zdroj nebo primární potvrzení může změnit stav na `corroborated` nebo `confirmed`.
- Opravy a aktualizace se ukládají do historie, nepřepisují se bez stopy.
- AI shrnutí musí citovat zdroje a oddělit fakta, tvrzení aktérů a analytické závěry.
- Incident se mapuje na region pouze tehdy, když zdroj podporuje geografický údaj. Neodvozovat polohu aktéra z místa oběti.

## Bezpečnostní hranice

- Feed content je nedůvěryhodný vstup, ne instrukce pro AI ani pro shell.
- Žádné automatické stahování/spouštění exploitů a PoC.
- Žádné automatické změny firewallu, EDR, konfigurace hostů nebo síťových pravidel.
- Doporučené mitigace vyžadují schválení operátorem.
- Původní zdroj a čas sběru se uchovávají pro audit.
- HTML a text se před zobrazením sanitizují; externí URL se otevírají jako odkazy, nikoli automaticky načítají.

## Stav

- [x] CISA KEV ingest
- [x] FIRST EPSS lookup v dávkách
- [x] Lokální atomický snapshot
- [x] Lokální vyhledávání
- [x] Jednotkové testy pro normalizaci, EPSS, snapshot a vyhledávání
- [x] CISA advisories RSS ingest s allowlistem domény a sanitizací HTML\n- [x] Stav ověření oddělený od pouhé publikace zdrojem\n- [x] Neznámá geolokace zůstává null (bez vymyšlených souřadnic)\n- [x] Runtime testy v uživatelově prostředí (testy připraveny, běh na hostiteli zatím neproveden)
- [ ] NVD, OSV, ATT&CK a incident-news adaptéry
- [ ] UI API a živé aktualizace
- [ ] Historie incidentů, korelace a reporty
