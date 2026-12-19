# Smart Contract Security – EVM & Solidity Research

<p>
<img src="https://img.shields.io/badge/domain-smart%20contracts-7c3aed?style=for-the-badge" alt="Smart contracts" />
<img src="https://img.shields.io/badge/stack-EVM%20%7C%20Solidity-0ea5e9?style=for-the-badge" alt="EVM Solidity" />
<img src="https://img.shields.io/badge/testing-fuzzing%20%26%20invariants-16a34a?style=for-the-badge" alt="Fuzzing and invariants" />
<img src="https://img.shields.io/badge/status-research%20baseline-f59e0b?style=for-the-badge" alt="Research baseline" />
</p>

## 1. Cíl a bezpečné prostředí

Smart contract security vyžaduje kombinaci čtení kódu, porozumění ekonomickému modelu, testování invariantů a analýzy oprávnění. Úspěšný test není jen nalezení podezřelého řádku; musí ukázat, jak chyba poruší vlastnost protokolu.

Používat lokální chain, lokální fork, testovací klíče a syntetickou likviditu. Mainnet a veřejné protokoly netestovat mimo explicitní pravidla programu; nikdy neprovádět skutečné přesuny cizích prostředků.

## 2. Architektura EVM a Solidity

Před testováním rozumět storage layout a slotům; calldata, memory a storage; ABI encoding/decoding; call, delegatecall a staticcall; revert a atomicity; events a jejich omezením jako důkazu; proxy patternům a upgradeability; gas limitům a DoS rizikům; access control a role hierarchy.

U proxy systémů mapovat implementation, admin, beacon, storage layout a upgrade authorization. Samotná existence proxy není chyba.

## 3. Bezpečnostní invarianty

Před psaním testů formulovat invarianty, například:
- Pouze oprávněná role může měnit kritickou konfiguraci.
- Součet účetních zůstatků odpovídá evidovaným aktivům.
- Výběr uživatele nepřekročí jeho nárok.
- Fee a rounding nemohou systematicky vytvářet neomezenou hodnotu.
- Jedna autorizace nemůže být použita v jiném kontextu.
- Upgrade zachová kompatibilitu storage.
- Paused stav skutečně blokuje definované operace.
- Session/permit má omezený scope, expiraci a nonce.

Invariant musí být přesný, měřitelný a testovatelný.

## 4. Typické třídy chyb

### Reentrancy
Analyzovat pořadí externích volání a změn stavu, callbacky a sdílené invarianty. Testovat pouze lokální kontrakty s kontrolovaným mock recipientem. Ověřit nejen klasickou reentrancy, ale i cross-function a read-only varianty v kontextu konkrétní architektury.

### Access control
Prověřit role, owner checks, initializer, admin transfer, emergency controls a funkce citlivé na konfiguraci. Hledat chybějící nebo nekonzistentní kontrolu, ne pouze veřejně volatelné funkce.

### Oracle a cenová logika
Rozumět zdroji ceny, freshness, manipulovatelnosti, decimals, fallbackům a časovému oknu. Ekonomické testy provádět na lokálním forku s deterministickými testovacími daty; nepokoušet se manipulovat živými pooly.

### Arithmetic a rounding
Prověřit jednotky, decimals, pořadí operací, zaokrouhlování a kumulativní chyby. Zapsat hranice vstupů a očekávané vlastnosti. Solidity 0.8+ kontroluje běžné přetečení, ale neřeší automaticky chyby jednotek a ekonomické zaokrouhlování.

### Signature a replay
Prověřit domain separation, chain binding, nonce, deadline, signer recovery a kontext podepisovaných dat. Testovat opakované použití pouze v lokálním prostředí.

### Upgradeability
Prověřit inicializaci, autorizaci upgradu, storage layout, kompatibilitu a možnost nechtěného převzetí administrace. Ověřit upgrade i rollback/omezení, pokud je podporováno.

### Flash-loan a ekonomické invarianty
Rozlišit technickou chybu od legitimního arbitrážního mechanismu. Modelovat protokol jako stavový a ekonomický systém; používat lokální fork a testovací aktiva.

### Cross-chain a bridge
Mapovat message origin, replay protection, finality, relayer trust, nonce a mapování assetů. Testovat syntetické zprávy a lokální simulace, nikoli živé bridge operace.

## 5. Doporučený workflow

1. Identifikovat chain, adresy, proxy a ověřený source code.
2. Připnout commit, compiler version, optimizer settings a dependency versions.
3. Pochopit ekonomický model a privilegované role.
4. Nakreslit call graph a trust boundaries.
5. Sepsat invarianty a předpoklady.
6. Projít kritické funkce manuálně.
7. Spustit statickou analýzu a klasifikovat nálezy.
8. Vytvořit unit, fuzz a invariant tests.
9. Reprodukovat kandidáta na lokálním forku.
10. Ověřit opravenou variantu a připravit minimální PoC.

## 6. Nástroje

| Nástroj | Role | Poznámka |
|---|---|---|
| [Foundry](https://getfoundry.sh/) | Build, unit tests, fuzzing, invariant tests, local fork | Primární vývojový/testovací toolkit |
| [Slither](https://github.com/crytic/slither) | Statická analýza Solidity | Výstup vyžaduje manuální triage |
| [Echidna](https://github.com/crytic/echidna) | Property-based fuzzing | Vyžaduje kvalitní properties |
| [Medusa](https://github.com/crytic/medusa) | Fuzzing EVM kontraktů | Vhodné pro hlubší exploraci stavů |
| [Solidity](https://docs.soliditylang.org/) | Jazyk a compiler docs | Verze compileru je součástí důkazu |

## 7. Fuzzing a invariant testing

Dobrá fuzzovací strategie definuje validní a invalidní vstupy; modeluje role a stavové přechody; kontroluje invariant po každé operaci; udržuje reprodukovatelný seed; ukládá minimalizovaný failing case; odděluje chybu test harnessu od chyby kontraktu.

Při každém nálezu uložit seed, calldata nebo sekvenci operací, verzi kontraktu a přesný příkaz pro reprodukci. Fuzzer output sám o sobě není report.

## 8. Severity a ekonomický dopad

Vyhodnotit, kdo může problém vyvolat; jaké předpoklady a privilegia potřebuje; která aktiva nebo účetní invarianty jsou dotčeny; zda je dopad přímý, nepřímý nebo pouze teoretický; zda existují limity, cooldown nebo ochranné mechanismy; zda lze dopad bezpečně doložit na lokálním forku.

Nevyčíslovat hypotetickou ztrátu jako skutečně realizovatelnou bez důkazu. Respektovat severity rubric konkrétního programu.

## 9. Report evidence

Přiložit chain ID a adresy kontraktů; commit a verified source reference; compiler a build settings; Foundry/Echidna/Slither verze; testovací příkaz a reprodukční seed; očekávaný a skutečný stav; relevantní eventy a storage hodnoty; fork block number; root cause, dopad, mitigace a limity.

Nikdy necommitovat privátní klíče ani RPC credentials.

## 10. Zdroje

- [OWASP Smart Contract Security Verification Standard](https://scs.owasp.org/SCSVS/)
- [OWASP Smart Contract Security Testing Guide](https://scs.owasp.org/SCSTG/)
- [Solidity Documentation](https://docs.soliditylang.org/)
- [Ethereum Smart Contract Security](https://ethereum.org/en/developers/docs/smart-contracts/security/)
- [Foundry Book](https://book.getfoundry.sh/)
- [Slither](https://github.com/crytic/slither)
- [Echidna](https://github.com/crytic/echidna)
- [EIP-4337](https://eips.ethereum.org/EIPS/eip-4337)
