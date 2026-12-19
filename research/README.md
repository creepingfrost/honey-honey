# RabbitHollow · Security Research Library

<p>
<img src="https://img.shields.io/badge/RabbitHollow-Security%20Research-7c3aed?style=for-the-badge" alt="RabbitHollow Security Research" />
<img src="https://img.shields.io/badge/status-active%20research-f59e0b?style=for-the-badge" alt="Active research" />
<img src="https://img.shields.io/badge/scope-authorized%20testing-16a34a?style=for-the-badge" alt="Authorized testing only" />
<img src="https://img.shields.io/badge/docs-Czech-2563eb?style=for-the-badge" alt="Czech documentation" />
</p>

> Technická knihovna pro vulnerability research, bug bounty, exploit analýzu, bezpečnost AI agentů, kryptopeněženek a aplikačních účtů. Důraz je na metodiku, reprodukovatelné důkazy a skutečný dopad.

## Obsah

| Oblast | Dokument | Zaměření |
|---|---|---|
| Metodika | [Bug Bounty Playbook](methodology/BUG-BOUNTY-PLAYBOOK.md) | Výběr programů, prioritizace, hunting workflow, triage a výplaty |
| Výzkum | [Exploit Analysis Framework](exploits/EXPLOIT-ANALYSIS-FRAMEWORK.md) | Root cause, exploit chain, variant analysis a bezpečná reprodukce |
| AI security | [AI Agent Security](ai-agent/AI-AGENT-SECURITY.md) | Prompt injection, paměť, MCP, nástroje a agentní oprávnění |
| Peněženky | [Wallet Security](web3/WALLET-SECURITY.md) | Správa klíčů, podpisy, dApps, WalletConnect a recovery |
| Smart kontrakty | [Smart Contract Security](web3/SMART-CONTRACT-SECURITY.md) | EVM, Solidity, invarianty, fuzzing a DeFi logika |
| Účty a API | [Account & API Security](account/ACCOUNT-API-SECURITY.md) | OAuth/OIDC, session, MFA, BOLA a business logic |
| Reporting | [Bounty Report Template](templates/BOUNTY-REPORT-TEMPLATE.md) | Struktura kvalitního a reprodukovatelného reportu |

## Důkazní úroveň

<img src="https://img.shields.io/badge/evidence-theory-64748b?style=flat-square" alt="Theory" /> Koncept nebo hypotéza; zatím nebyla ověřena v konkrétní implementaci.

<img src="https://img.shields.io/badge/evidence-lab%20verified-0ea5e9?style=flat-square" alt="Lab verified" /> Reprodukováno v lokální laboratoři nebo izolovaném testovacím prostředí.

<img src="https://img.shields.io/badge/evidence-target%20observed-8b5cf6?style=flat-square" alt="Target observed" /> Pozorováno na konkrétním cíli v rámci povoleného scope; důkaz a podmínky jsou zdokumentované.

<img src="https://img.shields.io/badge/evidence-owner%20confirmed-16a34a?style=flat-square" alt="Owner confirmed" /> Potvrzeno vlastníkem systému nebo nezávislým důkazem.

<img src="https://img.shields.io/badge/status-needs%20review-f59e0b?style=flat-square" alt="Needs review" /> Vyžaduje aktualizaci, reprodukci nebo odbornou kontrolu.

> Badge popisuje stav poznámky, nikoli závažnost chyby. Výstup scanneru ani tvrzení modelu samo o sobě nepotvrzuje zranitelnost.

## Povinný standard každé poznámky

1. Metadata: datum, stav, verze/specifikace a datum poslední kontroly.
2. Executive summary: co se zkoumá a proč.
3. Technické pozadí: architektura, protokol a datové toky.
4. Threat model: aktiva, aktéři, trust boundaries a předpoklady.
5. Attack surface: vstupy, výstupy, role, oprávnění a závislosti.
6. Mechanismus chyby: root cause a podmínky vzniku.
7. Testovací metodika: hypotézy, bezpečné kroky a očekávaný výsledek.
8. Validace: skutečný výsledek, negativní kontroly a limity.
9. Dopad: důvěrnost, integrita, dostupnost a ekonomické důsledky.
10. Mitigace: konkrétní opravy a regresní testy.
11. Bounty relevance: scope, policy, duplicate risk a PoC požadavky.
12. Zdroje: primární dokumentace, advisories, zdrojový kód a verze.

## Bezpečnostní pravidla

- Testovat pouze vlastní systémy, lokální laboratoře nebo cíle výslovně povolené aktuálním programem.
- Před každou relací uložit přesný scope, pravidla, limity a zakázané techniky.
- Nepoužívat cizí účty, tokeny, seed fráze, privátní klíče ani reálné prostředky.
- Nepřekračovat důkaz nezbytný k potvrzení problému; žádná exfiltrace, destrukce, persistence ani DoS.
- U Web3 preferovat lokální fork a testovací klíče.
- U AI agentů používat syntetické dokumenty, testovací tenanty a mock nástroje.
- Tajemství a osobní data redigovat; nikdy je necommitovat.
- Záznamy o akcích a důkazech musí být dohledatelné.

## Kvalita zdrojů

Preferované pořadí: primární specifikace a oficiální dokumentace; oficiální advisories a postmortem; zdrojový kód, testy a konkrétní commit/tag; peer-reviewed výzkum; komunitní write-upy jako vodítko, nikoli samostatný důkaz.

U každého zdroje uvádět datum přístupu a verzi, pokud existuje. Starší techniky znovu ověřit proti aktuální implementaci.

## Aktualizace

Dokumenty jsou živé. Při změně specifikace nebo nástroje aktualizovat verzi, datum, stav důkazu a dotčené části. Historické poznatky nemažeme bez vysvětlení; doplňujeme opravy a changelog.
