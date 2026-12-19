# Bug Bounty Research Playbook

<p>
<img src="https://img.shields.io/badge/domain-bug%20bounty-7c3aed?style=for-the-badge" alt="Bug bounty" />
<img src="https://img.shields.io/badge/focus-valid%20findings-16a34a?style=for-the-badge" alt="Valid findings" />
<img src="https://img.shields.io/badge/methodology-hypothesis--driven-0ea5e9?style=for-the-badge" alt="Hypothesis driven" />
<img src="https://img.shields.io/badge/status-research%20baseline-f59e0b?style=for-the-badge" alt="Research baseline" />
</p>

> Cíl: zvýšit podíl výzkumného času, který vede k validnímu, reprodukovatelnému a podle pravidel programu odměnitelnému nálezu. Nejde o maximalizaci počtu alertů ze scannerů.

## 1. Co znamená úspěšný bounty výsledek

Výsledek ovlivňuje několik nezávislých faktorů:

- **Scope fit:** testovaná komponenta je výslovně zahrnuta.
- **Reachability:** útočník se k chybné funkci skutečně dostane.
- **Novelty:** problém není známý, duplicitní nebo již opravený.
- **Exploitability:** existuje realistická cesta k porušení bezpečnostní vlastnosti.
- **Impact:** dopad je konkrétní a odpovídá klasifikaci programu.
- **Evidence quality:** jiný člověk dokáže výsledek reprodukovat.
- **Policy compliance:** testování dodrželo pravidla a limity.

Technicky zajímavý problém může být mimo scope, známý, neodměňovaný nebo bez prokazatelného dopadu. Proto se programová pravidla čtou před technickým testem.

## 2. Výběr programu – nevybírat pouze podle maximální odměny

Před zahájením vytvořit programový profil:

| Kritérium | Co zjistit | Proč |
|---|---|---|
| Scope | Domény, aplikace, API, mobilní balíčky, kontrakty | Vymezit oprávnění |
| Exclusions | Třídy chyb, third-party služby, DoS, social engineering | Omezit neodměňovanou práci |
| Reward bands | Rozpětí podle severity a podmínky výplaty | Ekonomická orientace |
| Testability | Dostupnost vlastních účtů, rolí a testovacích dat | Reprodukovatelnost |
| Rules | Rate limits, automatizace, zakázané testy | Bezpečnost a compliance |
| Disclosure | Embargo, koordinace, zveřejnění | Neohrozit program |
| History | Advisories, opravy, changelogy, veřejné nálezy | Odhad pokrytí a duplicit |
| Triage | Požadovaný formát PoC a důkazů | Připravit report správně |

### 2.1 Interní skórování

Každé kritérium ohodnotit 0–5 a připojit vysvětlení: jasnost scope, možnost bezpečného testování, technická shoda s vlastními znalostmi, transparentnost odměn a triage, dostupnost dokumentace a testovacích účtů, riziko duplicity (vyšší skóre znamená nižší riziko).

Skóre slouží pouze k porovnání kandidátů. Není predikcí pravděpodobnosti výplaty. Neodvozovat konkurenci jen z veřejných leaderboardů.

## 3. Scope lock a pravidla engagementu

Před každou relací:
1. Uložit URL a datum aktuálních pravidel.
2. Zapsat přesné in-scope assety.
3. Zapsat explicitní out-of-scope assety a third-party závislosti.
4. Zaznamenat povolené účty, testovací data a prostředí.
5. Nastavit konzervativní limity požadavků.
6. Zaznamenat verzi aplikace, commit, APK hash nebo adresu kontraktu a chain ID.
7. Připravit oddělené testovací identity.
8. Stanovit stop podmínky.

**Okamžitě zastavit**, pokud se objeví přístup k cizím datům, neočekávaný dopad na reálné prostředky, nestabilita služby, nejasný scope nebo potřeba destruktivního testu. Vyjasnění s programem je lepší než riskovat porušení pravidel.

## 4. Reconnaissance jako inventura attack surface

Recon není soutěž v počtu subdomén. Výstupem má být mapa systému a jeho trust boundaries.

Zmapovat uživatelské role a oprávnění; vstupní body jako UI, API, webhooky, deep links a importy; trust boundaries mezi klientem, backendem a poskytovatelem identity; citlivá aktiva; stavové přechody; SDK, knihovny, externí API, smart kontrakty a oracle.

Každou položku označit jako **potvrzenou**, **odvozenou** nebo **hypotézu** a uvést zdroj.

## 5. Hypothesis-driven testing

Místo náhodného zkoušení formulovat falsifikovatelnou hypotézu:

- **Asset:** co systém chrání?
- **Security property:** jaká vlastnost musí platit?
- **Boundary:** kde se mění důvěra nebo oprávnění?
- **Input/state:** co může testovací uživatel ovlivnit?
- **Expected behavior:** jak se má systém zachovat?
- **Failure condition:** jaký pozorovatelný výsledek by hypotézu potvrdil?
- **Safe validation:** jak ověřit problém bez zásahu do cizích dat nebo prostředků?

Příklad: „Uživatel A nesmí číst syntetický objekt vytvořený testovacím uživatelem B.“ Testovat dvěma vlastními účty, vlastními objekty a bez přístupu k cizím tenantům.

## 6. Manuální testování před automatizací

Automatizace je vhodná pro opakovatelné kontroly, ne pro nahrazení pochopení business logiky.

Doporučené pořadí:
1. Pochopit normální workflow.
2. Zmapovat role a oprávnění.
3. Zachytit baseline request/response.
4. Identifikovat bezpečnostní invarianty.
5. Změnit jednu proměnnou.
6. Porovnat očekávaný a skutečný stav.
7. Ověřit negativní scénáře.
8. Teprve potom automatizovat stabilní test.

Vyhnout se hromadnému fuzzingu proti produkčním cílům bez výslovného povolení.

## 7. Jak hledat chyby s vyšší hodnotou

Zaměřit se na bezpečnostní hranice a kritické business workflow: autorizace objektů a tenant isolation; změny identity, role a oprávnění; recovery a MFA fallback; schvalování finančních a administrativních operací; změny stavu a opakované zpracování; integrace a webhooky; importy/exporty; interpretace podpisů a transakcí; AI tool permissions a oddělení nedůvěryhodných dat od instrukcí.

U každé oblasti nejprve pochopit očekávanou bezpečnostní vlastnost. Testovat pouze s kontrolovanými účty a syntetickými daty.

## 8. Validace a false-positive reduction

Každý kandidát projde kontrolou:
- Lze výsledek opakovat z čistého stavu?
- Je příčina v testovaném produktu, ne v lokálním prostředí?
- Jsou nutné zvláštní role nebo konfigurace?
- Je dopad skutečný, nebo pouze teoretický?
- Je výsledek dosažitelný realistickým útočníkem?
- Nejde o očekávané chování nebo dokumentované omezení?
- Neexistuje známý report, advisory nebo release note?
- Lze dopad doložit minimálním důkazem?

Zaznamenávat i neúspěšné hypotézy. Negativní výsledek brání opakování slepých cest.

## 9. Ekonomika výzkumného času

Vést výzkumný deník s poli: program a asset; hypotéza; čas přípravy, testování a reportingu; stav new, investigating, disproved, validated, submitted, duplicate, accepted nebo paid; důvod uzavření; další bezpečný krok.

Užitečné metriky:
- Validated findings / research hours.
- Accepted reports / submitted reports.
- Duplicate rate.
- Out-of-scope rejection rate.
- Median time to validate.
- Median time to triage.
- Payout per hour, počítaný až z dostatečného historického vzorku.

Výplata je nejistá a ovlivňuje ji duplicita, severity, policy i rozhodnutí programu. Nepovažovat očekávanou odměnu za jistotu.

## 10. PoC a důkaz

PoC má být nejmenší bezpečný test, který dokazuje porušení bezpečnostní vlastnosti. Preferovat lokální reprodukci nebo staging, vlastní účty a syntetická data, lokální fork blockchainu a testovací klíče, redigované request/response a přesnou verzi s reprodukčními kroky.

Nepoužívat cizí účty, exfiltraci skutečných dat, reálné převody prostředků, persistence ani destruktivní operace jako důkaz.

## 11. Report a triage

Report musí odpovědět:
1. Co je zranitelné a kde?
2. Jaké předpoklady jsou nutné?
3. Jak se problém reprodukuje?
4. Jaký bezpečnostní invariant je porušen?
5. Jaký je konkrétní dopad a kdo jej může dosáhnout?
6. Jaké jsou limity a co nebylo testováno?
7. Jak lze problém opravit a regresně ověřit?

Komunikovat věcně, bez nadsazování severity. Pokud triage požádá o doplnění, reagovat reprodukčním důkazem a vysvětlením.

## 12. Po odeslání

Uchovat kopii reportu a důkazů; zaznamenat čas a stav; nepokračovat v testování dané zranitelnosti mimo povolený rozsah; retest provádět pouze s povolením; dodržet embargo a disclosure policy; zaznamenat poučení a aktualizovat checklist.

## Primární zdroje

- [OWASP WSTG – Bug Bounty Programs](https://owasp.org/www-project-web-security-testing-guide/latest/3-The_OWASP_Testing_Framework/1-Bug_Bounty_Programs/)
- [OWASP WSTG – Reporting](https://owasp.org/www-project-web-security-testing-guide/latest/5-Reporting/01-Reporting_Structure/)
- [HackerOne – Hackers](https://www.hackerone.com/hackers)
- [Bugcrowd – Vulnerability Rating Taxonomy](https://bugcrowd.com/vulnerability-rating-taxonomy)
- [Immunefi – Documentation](https://immunefi.com/docs/)
- [OWASP API Security Top 10](https://owasp.org/www-project-api-security/)

> Pravidla bounty programů se mění. Před každým engagementem ověřit aktuální policy přímo na stránce programu.
