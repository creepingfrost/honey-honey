# 🐇 HONEY HONEY — GLOBAL EYE
## Master Dev Notes

> **Stav:** Návrh cílové architektury a implementační roadmapy  
> **Větev:** feature/active  
> **Jazyk:** čeština  
> **Vize:** One world. Multiple data domains. One intelligence platform.

---

## 1. 🌍 Vize projektu

HONEY HONEY – GLOBAL EYE bude modulární analytická platforma propojující kybernetickou bezpečnost, OSINT, geografická data, produktovou analytiku, logistiku a AI.

Cílem není vytvořit kolekci izolovaných nástrojů. Jednotlivé moduly budou sdílet společné jádro, datové modely, zdroje, historii událostí, audit a analytické výstupy.

### Základní principy

- Modulární architektura a jasná rozhraní mezi komponentami.
- Lokální provoz jako výchozí možnost; cloudové služby pouze volitelně.
- Transparentní původ dat, čas získání, licence a míra jistoty.
- Bezpečnost, ochrana soukromí a auditovatelnost od začátku.
- Funkční nástroje místo pouhých demonstračních obrazovek.
- Připravenost na budoucí komerční SaaS, nikoli předčasná implementace SaaS infrastruktury.

## 2. 🧭 Přehled produktových domén

| Doména | Účel | Priorita |
|---|---|---|
| 🛡️ Cybersecurity Intelligence | Hrozby, síťová infrastruktura a obranná telemetrie | HIGH |
| 🌍 Global Geo Intelligence | Geografická, environmentální a krizová data | HIGH |
| 📦 Product Intelligence | Identifikace výrobků a nutriční analýza | MEDIUM |
| 🚚 Supply Chain Intelligence | Původ, distribuce a logistické odhady | MEDIUM |
| 🔎 Brand Authenticity | Ověřování pravosti a analýza podezřelých nabídek | MEDIUM |
| 🧠 AI & Reporting | Korelace, vysvětlitelné závěry a reporty | HIGH |

## 3. 🛡️ Cybersecurity Intelligence

| Modul | Funkce |
|---|---|
| Threat Intelligence | CVE, CISA KEV, EPSS a bezpečnostní upozornění |
| IP Intelligence | ASN, ISP, přibližná GeoIP, VPN/proxy/Tor indikátory a reputace |
| Domain Intelligence | DNS, certifikáty a dostupná historie domén |
| Network Intelligence | Analýza síťové infrastruktury a vlastních/labových sítí |
| Device Intelligence | Formát IMEI, kontrolní číslice a TAC identifikace |
| Threat Reputation | Reputace IP, URL, domén a hashů |
| Identity Exposure | Veřejně dostupné informace o únicích účtů |
| Deception Intelligence | Honeypoty, Cowrie události a obranné detekce |

**Výstupy:** normalizované indikátory, historie pozorování, vysvětlená reputace, mapování na MITRE ATT&CK a export reportů.

**Omezení:** IP adresa neposkytuje spolehlivou přesnou polohu osoby. IMEI není veřejný lokátor. Systém nebude obcházet operátory, získávat neveřejná lokalizační data ani tajně sledovat konkrétní osoby či zařízení.

## 4. 🌍 Global Geo Intelligence

| Modul | Funkce |
|---|---|
| Planetární observatoř | Interaktivní 3D planeta a geografické vrstvy |
| Satellite Intelligence | Veřejné satelitní snímky a metadata |
| Public Camera Intelligence | Oficiálně zveřejněné veřejné streamy s odpovídajícími právy |
| Aviation Intelligence | Veřejná civilní letecká data |
| Maritime Intelligence | Veřejná námořní data |
| Crisis Intelligence | Krizové a humanitární události |
| Environmental Intelligence | Počasí, požáry, povodně a zemětřesení |
| Change Detection | Porovnávání geografických změn v čase |

### 3D observatoř

- Rotace, zoom a výběr geografické oblasti.
- Vrstvy událostí podle typu a zdroje.
- Časová osa a filtrování.
- Detail události včetně původu, času a důvěryhodnosti.
- Propojení s ostatními analytickými doménami.

V krizových a válečných oblastech se zaměříme na veřejná, historická nebo vhodně zpožděná data, humanitární situaci, životní prostředí a infrastrukturu. Nebudeme vytvářet živé přesné sledování vojenských jednotek, dronů ani operačních tras.

## 5. 📦 Product Intelligence

| Modul | Funkce |
|---|---|
| Barcode Scanner | EAN, UPC, GTIN a QR |
| Visual Recognition | Identifikace výrobku podle fotografie |
| Product Database | Produktové informace a varianty |
| Manufacturer Intelligence | Výrobce a deklarovaný původ |
| Nutrition Analyzer | Nutriční hodnoty |
| Package Calculator | Přepočet na celé balení a porci |
| Product Risk | Svolávací akce a bezpečnostní upozornění |

### Nutriční analytika

Podporované hodnoty podle dostupnosti zdrojových dat:

- Energie v kcal a kJ.
- Bílkoviny, sacharidy, cukry a tuky.
- Nasycené tuky, vláknina a sůl.
- Dostupné vitaminy a minerální látky.
- Přepočet na 100 g / 100 ml, celé balení a zvolenou porci.

Deklarované hodnoty, výpočty a AI odhady musí být jasně rozlišeny. Každá hodnota musí mít dohledatelný zdroj.

### Výchozí zdroje k prověření

- Open Food Facts.
- Open Beauty Facts.
- Open Products Facts.
- GS1 a GS1 Digital Link.
- Oficiální produktové katalogy výrobců.

Před integrací ověřit aktuální API, limity, licenci a podmínky redistribuce.

## 6. 🚚 Supply Chain Intelligence

| Modul | Funkce |
|---|---|
| Manufacturer Intelligence | Výrobci a doložené výrobní lokality |
| Transport Cost Engine | Odhad nákladů dopravy |
| Supply Chain Tracker | Dostupná historie distribučního řetězce |
| 3D Route Visualization | Geografická vizualizace trasy |
| Carbon Footprint | Orientační uhlíková stopa |
| Product Timeline | Chronologie produktových událostí |

### Logistické výpočty

Model může pracovat se vzdáleností, hmotností, rozměry, druhem dopravy, cenovými parametry, překladišti a odhadovanou dobou přepravy.

Příklad modelované trasy:

~~~text
Výrobce → logistické centrum → mezinárodní přeprava → distribuční centrum → prodejna
~~~

**Důležité:** GTIN/EAN neobsahuje skutečnou historii přepravy. Skutečné události lze zobrazit jen při existenci důvěryhodných záznamů. Modelované uzly a trasy musí být označeny jako odhad.

## 7. 🔎 Brand Authenticity

| Modul | Funkce |
|---|---|
| Legit Check | Analýza dostupných důkazů pravosti |
| Visual Comparison | Porovnání s oficiálními fotografiemi |
| Serial Verification | Kontrola dostupných sériových identifikátorů |
| Seller Intelligence | Analýza veřejných informací o prodejci |
| Counterfeit Intelligence | Evidence veřejných indicií podezřelých nabídek |

### Výsledné stavy

- 🟢 **VERIFIED** – potvrzeno důvěryhodným autoritativním systémem.
- 🔵 **HIGH CONFIDENCE** – více nezávislých podpůrných důkazů.
- 🟠 **SUSPICIOUS** – zjištěné nesrovnalosti.
- ⚪ **UNVERIFIED** – nedostatek informací.

Vyhledávání podezřelých veřejných nabídek může zahrnovat porovnání fotografií, popisů, cen a prodejních profilů. Odkazy slouží jako analytické důkazy, nikoli jako katalog pro nákup padělků. Platforma, prodejce a konkrétní výrobek se posuzují odděleně. Samotná přítomnost na tržišti není důkazem padělání.

## 8. 🧠 AI & Reporting

| Modul | Funkce |
|---|---|
| AI Analyst | Shrnutí a analýza dostupných informací |
| Event Correlation | Korelace událostí napříč doménami |
| Confidence Engine | Hodnocení důvěryhodnosti a kvality |
| Timeline Engine | Chronologie pozorování a událostí |
| Reporting Studio | Export a automatické reporty |
| Source Intelligence | Evidence původu, licencí a aktualizací |

AI musí oddělovat zdrojová fakta, odvozené závěry a hypotézy. Musí upozorňovat na rozpory a chybějící údaje. Externí obsah je nedůvěryhodný vstup, nikoli instrukce pro AI.

## 9. 🏗️ Cílová technická architektura

| Vrstva | Preferovaná technologie |
|---|---|
| Backend API | Python, FastAPI |
| Validace | Pydantic |
| Databáze | SQLite pro první lokální fázi, následně PostgreSQL |
| Geografická data | PostGIS |
| Cache | SQLite / Redis podle reálné potřeby |
| Frontend | Stávající HTML/CSS/JavaScript, postupně TypeScript dle potřeby |
| 3D geodata | Vyhodnotit CesiumJS a MapLibre GL JS |
| AI | Oddělený adapter pro lokální modely a cloudové API |
| Testování | pytest a integrační testy |
| Kontejnery | Docker tam, kde přináší provozní hodnotu |

### Logické členění

~~~text
Frontend / Command Interface
          |
       API Layer
          |
      Core Services
          |
  +-------+--------+----------------+
  |       |        |                |
Auth   Source    Event            Audit
       Registry  Engine            Log
  |       |        |                |
  +-------+--------+----------------+
          |
     Domain Modules
          |
  +-------+--------+----------+----------+
  |       |        |          |          |
 Cyber   Geo    Product   Supply Chain  Brand
          |
     AI & Reporting
          |
  Database / Cache / External Sources
~~~

### Společný datový kontrakt

Každý normalizovaný záznam má podle povahy dat obsahovat:

- id
- source_id
- entity_type
- entity_id
- observed_at
- collected_at
- valid_until
- location (pokud je relevantní)
- confidence
- verification_status
- license
- raw_reference

Datový model musí rozlišovat čas události od času získání dat. Ne všechny zdroje budou poskytovat všechna pole.

## 10. 🎨 Design System & UX

**Vizuální inspirace:** Linear, Vercel, Raycast a profesionální analytické pracovní stanice.

- Dark-first rozhraní.
- Grafitové a antracitové plochy.
- Jemné cyan/modré akcenty.
- Oranžová pro upozornění, červená pro kritické stavy.
- Čistá typografie a konzistentní spacing.
- Přehledná hierarchie a střídmá vizualizace.
- Responzivní layout.
- Přístupnost a respektování prefers-reduced-motion.

Každý ovládací prvek musí mít funkční chování. Demo obrazovky a syntetická data musí být viditelně označeny. UI nesmí předstírat dostupnost zdroje, který není připojen.

## 11. 🗺️ Implementační roadmap

| Etapa | Obsah | Priorita |
|---|---|---|
| 01 | Audit, architektura, datové modely, API a design system | CRITICAL |
| 02 | Cybersecurity Intelligence | HIGH |
| 03 | Global Geo Intelligence a datové zdroje | HIGH |
| 04 | 3D Observatory Engine | HIGH |
| 05 | Product Intelligence | MEDIUM |
| 06 | Supply Chain Intelligence | MEDIUM |
| 07 | Brand Authenticity | MEDIUM |
| 08 | AI Analyst a Reporting | HIGH |
| 09 | Integrace, QA a bezpečnostní hardening | CRITICAL |

### Orientační rozložení plánovacího úsilí

~~~text
Core Architecture       ███████████████  15 %
Cybersecurity           ██████████████   14 %
Global Geo              ███████████████  15 %
3D Observatory          █████████████    13 %
Product Intelligence    ███████████      11 %
Supply Chain             █████████        9 %
Brand Authenticity       ███████          7 %
AI & Reporting           ████████████     12 %
Integration & QA         ████             4 %
~~~

Procenta jsou pouze plánovací odhad, nikoliv naměřená pracnost. Po auditu se upraví podle skutečných závislostí a rozsahu.

## 12. 🔧 Závazný pracovní postup vývoje

### 1 — ANALYZE
Nejdříve zkontrolovat Git stav, větev, historii, strukturu repozitáře, Python moduly, frontend, API, testy, závislosti a dokumentaci. Zachovat existující funkce a rozpracované změny.

### 2 — DESIGN
Před implementací připravit návrh datových modelů, API kontraktů, rozhraní, závislostí, bezpečnostních hranic a akceptačních kritérií.

### 3 — IMPLEMENT
Implementovat malé samostatné celky s jasným rozhraním, validací vstupů, ošetřením chyb a bezpečným ukládáním dat. Nepřepisovat funkční části bez důvodu.

### 4 — TEST
Podle změny spouštět syntaktické kontroly, unit testy, integrační a API testy, regresní testy a bezpečnostní kontroly.

### 5 — REVIEW
Znovu načíst změněné soubory, zkontrolovat diff, návaznosti, bezpečnost a skutečné výsledky testů. Neověřené oblasti výslovně označit.

### 6 — COMMIT
Pracovat na větvi feature/active. Změny commitovat průběžně v logických celcích. Příklady:

~~~text
🏗️ Přidávám společné jádro platformy
🛡️ Rozšiřuji IP Intelligence
🌍 Integruji geografické datové zdroje
🧪 Přidávám regresní testy
🎨 Vylepšuji analytické rozhraní
~~~

### 7 — DOCUMENT
Každá dokončená etapa musí mít českou dokumentaci, návod ke spuštění, konfiguraci, zdroje dat, bezpečnostní poznámky, omezení a výsledky testování.

Skutečné nezávislé subagenty nejsou předpokladem tohoto plánu. Práci lze rozdělit na samostatné technické oblasti a kontrolovat jejich kompatibilitu; nesmí se předstírat paralelní autonomní vývoj.

## 13. 🔒 Bezpečnostní standard

- Princip nejmenších oprávnění.
- Žádné tajné klíče v repozitáři.
- Validace externích dat a ochrana proti SSRF.
- Limity požadavků, velikostí vstupů a parsování.
- Audit citlivých operací.
- Bezpečná práce s nedůvěryhodnými logy a dokumenty.
- Oddělení analytiky od automatických akcí.
- Explicitní oprávnění pro nástroje AI.
- Potvrzení uživatele před citlivou nebo nevratnou akcí.
- Minimalizace osobních údajů.
- Respektování licencí, kvót a podmínek zdrojů.

## 14. 💻 Provozní strategie

Primární vývoj bude probíhat bez PowerShellu, s využitím Pythonu a běžných multiplatformních nástrojů.

Příklad lokálního spuštění na Unix-like systému:

~~~bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python server.py
~~~

### Provozní režimy

**LOCAL**
- Lokální API, databáze a cache.
- Volitelný lokální AI model.
- Základní funkce bez povinného cloudového účtu.

**HYBRID**
- Lokální analytické jádro.
- Veřejné externí zdroje.
- Synchronizace a cache.
- Volitelné cloudové AI API.

**FUTURE SAAS**
- Oddělení zákaznických účtů a tenantů.
- Role a oprávnění.
- Monitoring, kvóty a správa nákladů.
- Předplatné a provozní administrace.

SaaS funkce se budou navrhovat až po stabilizaci lokálního jádra.

## 15. 📋 Definition of Done

Modul není dokončen pouze proto, že má hotové grafické rozhraní.

- [ ] Backendová logika funguje.
- [ ] UI je funkční a responzivní.
- [ ] Datové zdroje jsou ověřené a jejich licence zkontrolované.
- [ ] Neplatná data jsou bezpečně odmítána.
- [ ] Demo data jsou jasně označená.
- [ ] Výstupy mají původ a čas.
- [ ] Jsou dostupné automatizované testy.
- [ ] Nejsou známé nevyřešené kritické bezpečnostní chyby.
- [ ] Integrace se zbytkem systému je ověřena.
- [ ] Dokumentace odpovídá skutečnému stavu.

## 16. 🚀 První konkrétní úkol — Phase 01

### Project Audit & Architecture

1. Načíst Git stav a historii větve feature/active.
2. Zmapovat strukturu repozitáře.
3. Projít honey.py, server.py a všechny intelligence moduly.
4. Projít testy a závislosti.
5. Projít ui/index.html a současnou planetární observatoř.
6. Zkontrolovat dokumentaci.
7. Identifikovat duplicity, architektonické problémy a bezpečnostní nedostatky.
8. Sepsat funkce, které musí zůstat zachované.
9. Navrhnout cílovou strukturu, databázi a API.
10. Připravit prioritizovaný implementační backlog.

### Povinné výstupy auditu

- Technický audit současného stavu.
- Seznam zachovaných funkcí.
- Seznam nedostatků a rizik.
- Cílová architektura.
- Návrh struktury souborů.
- Databázový návrh.
- API specifikace.
- Migrační plán bez ztráty funkcí.
- Implementační backlog s akceptačními kritérii.

---

## 17. 🐇 Vývojová filozofie

HONEY HONEY – GLOBAL EYE nebude postavený na množství funkcí, ale na kvalitě jejich propojení.

**BUILD REAL SYSTEMS. VERIFY EVERYTHING.**

Nebudeme:
- Přepisovat funkční části bez důvodu.
- Vytvářet nefunkční tlačítka.
- Zaměňovat demo data za reálná.
- Vydávat odhady za ověřené skutečnosti.
- Přidávat nové velké moduly mimo schválený plán.
- Obětovat bezpečnost kvůli rychlosti vývoje.

Budeme:
- Analyzovat.
- Navrhovat.
- Implementovat.
- Testovat.
- Kontrolovat.
- Dokumentovat.
- Průběžně zlepšovat.

### FINÁLNÍ CÍL

Vybudovat profesionální, modulární a bezpečnou analytickou platformu, která propojuje informace z kybernetického prostoru, geografických dat, produktů a globálních dodavatelských řetězců do jednoho přehledného analytického prostředí.

**HONEY HONEY — GLOBAL EYE**  
*One world. Multiple data domains. One intelligence platform.* 🐇
