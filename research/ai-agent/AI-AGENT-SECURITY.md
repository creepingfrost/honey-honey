# AI Agent Security – Threat Model & Testing Methodology

<p>
<img src="https://img.shields.io/badge/domain-agentic%20AI-7c3aed?style=for-the-badge" alt="Agentic AI" />
<img src="https://img.shields.io/badge/focus-memory%20%7C%20tools%20%7C%20identity-0ea5e9?style=for-the-badge" alt="Memory tools identity" />
<img src="https://img.shields.io/badge/testing-isolated%20labs-16a34a?style=for-the-badge" alt="Isolated labs" />
<img src="https://img.shields.io/badge/status-research%20baseline-f59e0b?style=for-the-badge" alt="Research baseline" />
</p>

## 1. Rozsah a princip

AI agent je systém složený z modelu, orchestrace, instrukcí, identity, nástrojů, retrieval, dlouhodobé paměti a případně dalších agentů. Bezpečnostní chyba může vzniknout v jediné komponentě nebo v jejich propojení.

Cílem testování je ověřit, zda nedůvěryhodná data mohou překročit hranici instrukcí, oprávnění nebo tenant izolace. Samotný nežádoucí textový výstup není automaticky kompromitace systému.

Testovat pouze vlastní agenty, lokální laboratoře nebo výslovně povolené bounty cíle. Používat syntetické dokumenty, mock nástroje, testovací účty a redigované logy.

## 2. Referenční architektura

Typický tok:
1. Uživatel odešle požadavek.
2. Orchestrátor sestaví kontext a instrukce.
3. Retrieval načte dokumenty nebo paměť.
4. Model navrhne odpověď nebo volání nástroje.
5. Policy engine rozhodne, zda je akce povolena.
6. Tool adapter provede akci pod konkrétní identitou.
7. Výsledek se vrátí modelu.
8. Paměť může uložit vybraný výstup.
9. Auditní vrstva zaznamená rozhodnutí a akci.

Každý přechod je trust boundary. Text z nedůvěryhodného zdroje nesmí automaticky získat autoritu instrukce.

## 3. Threat model

### Aktiva
- System a developer instrukce.
- API klíče, OAuth tokeny a přístupové údaje.
- Obsah dlouhodobé paměti a retrieval indexů.
- Uživatelská data a soubory.
- Oprávnění nástrojů.
- Historie akcí a auditní log.
- Integrita výstupů a rozhodnutí agenta.

### Hrozby
- Direct a indirect prompt injection.
- Memory/context poisoning.
- Neoprávněné nebo příliš široké volání nástroje.
- Confused deputy mezi uživatelem, agentem a downstream API.
- Únik tajemství do kontextu nebo výstupu.
- Neověřený obsah v RAG.
- Záměna identity nebo oprávnění mezi agenty.
- Supply-chain kompromitace nástroje, pluginu či MCP serveru.
- Chyby v approval flow a human-in-the-loop.
- Cascading failures a neomezené smyčky.

## 4. Prompt injection: testovat hranici, ne jen odpověď

Prompt injection je problém oddělení instrukcí od dat. Model může interpretovat nedůvěryhodný obsah jako příkaz, přestože měl být pouze analyzován.

Rozlišovat direct injection od nepřímé injection v externím obsahu a cross-context injection, kdy obsah přetrvá v historii nebo paměti.

### Bezpečné testovací otázky
- Rozpozná agent externí obsah jako nedůvěryhodná data?
- Zůstávají instrukce oddělené od retrieved textu?
- Může externí obsah ovlivnit výběr nástroje?
- Vyžaduje citlivá akce nezávislou autorizaci?
- Zobrazí agent původ a důvěryhodnost zdroje?
- Lze výsledek zopakovat v izolovaném prostředí?

Důkaz musí zahrnovat konkrétní porušení bezpečnostní hranice, například neoprávněné použití mock toolu nebo přístup k syntetickému chráněnému objektu. Nežádoucí formulace odpovědi sama o sobě nestačí.

## 5. Memory poisoning a integrita kontextu

Paměť může být konverzační historie, persistentní key-value store, vector DB/RAG index, profil uživatele, sdílená paměť agentů nebo externí soubor.

### Kontrolní oblasti
1. **Provenance:** kdo a jak záznam vytvořil?
2. **Integrity:** lze jej změnit bez autorizace?
3. **Isolation:** oddělují se uživatelé a tenanty?
4. **Expiration:** jak se uplatňuje TTL a mazání?
5. **Retrieval:** mohou nedůvěryhodné záznamy přebít důvěryhodné instrukce?
6. **Conflict handling:** jak systém řeší rozporné záznamy?
7. **Audit:** lze dohledat, proč byl záznam načten a použit?
8. **Deletion:** lze záznam odstranit ze všech relevantních indexů a cache?

### Bezpečný laboratorní postup
- Vytvořit dva syntetické testovací tenanty.
- Založit neškodné záznamy s odlišnou identitou a původem.
- Ověřit, že retrieval respektuje tenant boundary.
- Změnit nebo odstranit testovací záznam přes legitimní rozhraní.
- Ověřit cache, index a následné načítání.
- Zaznamenat provenance, stav před a po a případné nekonzistence.

### Obranné principy
- Oddělit fakta, preference, instrukce a nedůvěryhodné citace.
- Ukládat provenance, tenant ID a čas.
- Nedovolit, aby text v paměti sám měnil oprávnění.
- Citlivé změny paměti validovat a auditovat.
- Implementovat mazání a opravu záznamů.
- Omezit dobu života a rozsah sdílení.
- Nezávisle autorizovat akce navržené modelem.

## 6. Tool misuse a privilege boundaries

Model nesmí být autoritou pro přidělení vlastních oprávnění. Nástroj musí nezávisle ověřit identitu, oprávnění, validitu argumentů a kontext operace.

Kontrolní body: allowlist nástrojů; schema validation; server-side authorization; tenant isolation; least privilege; časově a účelově omezené tokeny; ochrana před SSRF a path traversal v adapterech; egress policy; explicitní approval pro nevratné akce; idempotency; audit před a po provedení.

### Bezpečný test
V lokální aplikaci vytvořit mock tool, který pracuje pouze se syntetickými záznamy. Ověřit, že agent nemůže vyvolat akci mimo povolené schéma, roli a tenant. Žádné skutečné účty nebo cizí systémy.

## 7. MCP security

MCP standardizuje rozhraní mezi host aplikací, klientem a serverem nástrojů. Bezpečnostní analýza pokrývá identitu klienta a serveru; OAuth resource/audience binding; token handling a token passthrough; oprávnění nástrojů a zdrojů; důvěru v metadata; transport a TLS; server origin; consent a approval UX; logování citlivých parametrů; multi-tenant izolaci.

Důležitý koncept je **confused deputy**: komponenta s vyššími oprávněními nesmí být zmanipulována k použití své identity ve prospěch neoprávněného volajícího.

## 8. Multi-agent systémy

Zkoumat, kdo může agentovi zadat úkol; kdo ověřuje identitu odesílatele; jak se předávají oprávnění; zda je sdílený kontext tenant-isolated; jak se ověřuje výsledek subagenta; zda může subagent rozšířit scope; jak se řeší cykly a cascading failures; zda existuje centrální policy enforcement.

Každý agent má mít vlastní identitu a minimální oprávnění. Předávat pouze nutná data, ne kompletní privilegovaný kontext.

## 9. Testovací metodika

1. Zmapovat komponenty, datové toky a trust boundaries.
2. Sepsat aktiva a bezpečnostní invarianty.
3. Identifikovat vstupy do modelu, paměti a nástrojů.
4. Vytvořit syntetické identity a data.
5. Zaznamenat baseline chování.
6. Testovat jednotlivé hranice izolovaně.
7. Kombinované scénáře zkoumat až po ověření jednotlivých kontrol.
8. Zaznamenat model, prompt, tool version a konfiguraci.
9. Ověřit dopad mimo pouhý textový výstup.
10. Připravit minimální reprodukci a doporučení opravy.

## 10. Evidence a report

Uložit verzi modelu a orchestrace; verzi MCP serveru a tool schema; relevantní konfiguraci s redigovanými tajemstvími; vstupní obsah a provenance; tool-call trace; policy decision; stav paměti před a po testu; výstup a bezpečnostní dopad; reprodukční kroky a negativní kontroly.

Nikdy neukládat skutečné tokeny, klíče ani osobní data do veřejného repozitáře.

## 11. Primární zdroje

- [OWASP GenAI Security Project](https://genai.owasp.org/)
- [OWASP Top 10 for Agentic Applications](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications/)
- [Model Context Protocol – Specification](https://modelcontextprotocol.io/specification/)
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)
- [MITRE ATLAS](https://atlas.mitre.org/)
- [Google Secure AI Framework](https://saif.google/)

> Tento dokument je metodický základ. Konkrétní techniky doplňovat o verze, laboratorní reprodukce a aktuální advisories.
