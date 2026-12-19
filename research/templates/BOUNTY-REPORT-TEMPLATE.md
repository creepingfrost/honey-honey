# Bug Bounty Report – Template

<p>
<img src="https://img.shields.io/badge/template-bug%20bounty-7c3aed?style=for-the-badge" alt="Bug bounty template" />
<img src="https://img.shields.io/badge/quality-reproducible%20evidence-16a34a?style=for-the-badge" alt="Reproducible evidence" />
<img src="https://img.shields.io/badge/status-ready%20to%20copy-0ea5e9?style=for-the-badge" alt="Ready to copy" />
</p>

> Vyplňovat pouze ověřenými fakty. Neznámé údaje označit jako neznámé. Nepřehánět dopad ani severity. Před odesláním znovu zkontrolovat aktuální požadavky konkrétního programu.

## 1. Summary

**Title:** [Konkrétní název chyby + dotčená komponenta]

**Asset:** [Přesný in-scope asset]

**Vulnerability class:** [CWE / kategorie]

**Severity:** [Podle rubric programu]

**Status:** [Validated / Submitted / Accepted / Duplicate / Informational]

## 2. Executive summary

Stručně popiš, co je chybně implementováno; kdo může problém vyvolat a za jakých podmínek; jakou bezpečnostní vlastnost problém porušuje; jaký je doložený dopad.

Nepoužívej hypotetické scénáře jako prokázaný dopad.

## 3. Scope and prerequisites

- Program:
- Policy URL:
- Datum kontroly policy:
- In-scope asset:
- Dotčená verze/commit:
- Nutná role:
- Nutná interakce uživatele:
- Testovací prostředí:
- Omezení testu:

## 4. Technical details

### Root cause
[Vysvětli chybu v návrhu nebo implementaci. Uveď relevantní komponentu, endpoint, funkci nebo stavový přechod.]

### Preconditions
[Co musí být splněno, aby byla chyba dosažitelná?]

### Expected behavior
[Jak se má systém bezpečně zachovat?]

### Actual behavior
[Co se prokazatelně děje?]

## 5. Reproduction steps

1. [Krok v testovacím prostředí]
2. [Krok s vlastním testovacím účtem]
3. [Minimální vstup nebo akce]
4. [Pozorovatelný výsledek]
5. [Jak výsledek bezpečně ověřit]

Reprodukce musí být deterministická a nesmí vyžadovat cizí účet, data nebo prostředky.

## 6. Proof of Concept and evidence

- Příkaz / test:
- Relevantní request/response:
- Screenshot / video:
- Log / trace:
- Testovací identita:
- Verze nástroje:
- Reprodukční seed:
- Expected vs actual:

Všechny tokeny, cookies, osobní údaje, seed phrases, private keys a citlivé hodnoty před sdílením odstranit nebo nahradit syntetickými daty.

## 7. Impact

Popiš dopad podle důvěrnosti, integrity, dostupnosti, finančního dopadu (pokud je doložen), dotčených uživatelů/aktiv, předpokladů útočníka a omezení scope.

Rozlišovat mezi prokázaným dopadem a potenciálními důsledky. Neprovádět destruktivní test jen kvůli demonstraci severity.

## 8. Severity rationale

- Rubric programu:
- Navržená úroveň:
- Důvody:
- Předpoklady:
- Ochranné mechanismy:
- Co by severity snížilo/zvýšilo:

Severity musí odpovídat konkrétní policy, ne pouze obecné intuici.

## 9. Remediation

Doporučit opravu root cause, server-side validaci/autorizaci, bezpečné výchozí chování, regresní test a monitoring nebo audit, pokud je relevantní.

## 10. Limitations and disclosure

- Co nebylo testováno:
- Známé limity PoC:
- Third-party závislosti:
- Další relevantní poznámky:
- Datum posledního ověření:

## 11. Researcher checklist

- [ ] Asset je přesně in-scope.
- [ ] Aktuální policy byla přečtena a uložena.
- [ ] Nález je reprodukovatelný.
- [ ] Root cause je vysvětlen.
- [ ] Reachability je doložena.
- [ ] Dopad není nadsazený.
- [ ] PoC používá vlastní účty a syntetická data.
- [ ] Důkazy neobsahují tajemství ani osobní údaje.
- [ ] Severity odpovídá pravidlům programu.
- [ ] Report obsahuje konkrétní mitigaci.
- [ ] Nebyl překročen scope ani limit testování.
