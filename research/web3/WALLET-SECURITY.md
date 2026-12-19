# Crypto Wallet Security – Testing Methodology

<p>
<img src="https://img.shields.io/badge/domain-Web3%20wallets-7c3aed?style=for-the-badge" alt="Web3 wallets" />
<img src="https://img.shields.io/badge/focus-key%20%26%20transaction%20security-0ea5e9?style=for-the-badge" alt="Key and transaction security" />
<img src="https://img.shields.io/badge/labs-test%20wallets%20only-16a34a?style=for-the-badge" alt="Test wallets only" />
<img src="https://img.shields.io/badge/status-research%20baseline-f59e0b?style=for-the-badge" alt="Research baseline" />
</p>

## 1. Rozsah a bezpečnostní zásady

Peněženka je systém správy identity a kryptografických oprávnění, nikoli pouze UI pro zobrazení zůstatku. Analýza pokrývá klienta, úložiště klíčů, podpisové rozhraní, dApp komunikaci, backend, recovery a smart account logiku.

Testovat pouze vlastní peněženky, testovací účty, lokální chain/fork a programem výslovně povolené assety. Nikdy nepracovat s cizí seed phrase, privátním klíčem, účtem ani reálnými prostředky.

## 2. Architektonické vrstvy

1. **Key custody:** generování, import, derivace, uložení a odstranění klíčů.
2. **Signing:** sestavení zprávy/transakce, hashování, podpis a ověření.
3. **Transaction interpretation:** dekódování calldata, chain ID, hodnoty a cílové adresy.
4. **dApp connectivity:** injected provider, WalletConnect, deep links a session permissions.
5. **Account lifecycle:** vytvoření, import, recovery, rotace a obnova.
6. **Backend/API:** synchronizace, portfolio, relayer, notification a analytika.
7. **Smart account:** owners, guardians, modules, session keys a upgrade logic.

## 3. Key management a lokální úložiště

Zkoumat, kde vzniká seed a jak se generuje entropie; jak probíhá derivace klíčů a jaké derivation paths se podporují; zda jsou citlivá data šifrována v klidu; jak se zachází s klíči v paměti procesu; zda logy, crash reporty, clipboard nebo telemetry neobsahují tajemství; jak funguje export, import, backup a odstranění; jak se aplikace chová při lock/unlock a background/foreground; jaké ochrany poskytuje OS keystore/keychain.

Používat pouze nově vytvořené testovací seed fráze. Neprovádět pokusy s cizími zálohami ani reálnými uživatelskými daty.

## 4. Transaction signing a interpretace

Bezpečnostní hranice neleží pouze v kryptografickém podpisu. Kritické je, zda uživatel skutečně schválí stejná data, která jsou následně podepsána a odeslána.

Kontrolovat chain ID a ochranu proti replay; cílovou adresu a hodnotu; dekódování calldata a lidsky čitelný popis operace; rozdíl mezi zobrazovanými a podepisovanými daty; nonce, deadline a fee parametry; EIP-712 domain separator a typed data; sign message vs. sign transaction; chování při změně sítě nebo účtu během approval; simulaci transakce a její limity.

### Bezpečná validace
Na lokálním forku nebo testovací síti vytvořit neškodné kontrakty a testovací účty. Porovnat payload zobrazený UI, payload předaný signeru a skutečně podepsaná data. Důkazem je reprodukovatelný nesoulad, ne pokus o převod reálných prostředků.

## 5. dApp komunikace a WalletConnect

Zkoumat původ dApp a identitu protistrany; povolené chainy a účty; rozsah session namespaces a methods; životnost session a její revokaci; zda disconnect skutečně ruší oprávnění; zda se požadované metody zobrazují uživateli srozumitelně; chování při přepnutí účtu nebo chainu; deep link a callback validaci; replay a opakované requesty; izolaci mezi různými dApp sessions.

Používat vlastní testovací dApp a vlastní peněženku. Nevyžadovat podpisy od cizích uživatelů.

## 6. Browser extension a mobilní klient

### Browser extension
- Content script a background/service worker trust boundary.
- Message passing a validace sender origin.
- Přístup k extension storage.
- CSP a remote code restrictions.
- Doménové oprávnění a injected provider.
- Upgrade/update mechanismus.
- Izolace webového obsahu od privilegované části.

### Android/iOS
- Exported components a intent/deep link handling.
- App links a verified domains.
- Android Keystore / iOS Keychain.
- Backup a debug konfigurace.
- WebView JavaScript bridge.
- Screenshot/clipboard a citlivé obrazovky.
- Lokální databáze a logy.
- Root/jailbreak signal jako doplňková, nikoli jediná ochrana.

## 7. Recovery a account lifecycle

Testovat s vlastním účtem reset PIN/password; obnovu ze seedu; guardian/social recovery; rotaci owner key; revokaci starých sessions; změnu e-mailu nebo identity; recovery cooldown a approval; ztrátu zařízení a revokaci; chování při souběžných recovery požadavcích.

Důležitý invariant: recovery nesmí obejít bezpečnostní úroveň, kterou systém vyžaduje při běžné změně oprávnění.

## 8. Smart accounts a session permissions

U programovatelných účtů zkoumat owner validation; session key scope a expiraci; povolené kontrakty, metody a limity; revokaci session keys; module installation/removal; upgrade authorization; guardian threshold a recovery delays; paymaster a bundler trust boundaries; chování při chybě validace UserOperation.

Každý test provádět na lokálním forku a s testovacími klíči.

## 9. Testovací matice

| Oblast | Bezpečnostní invariant | Typ důkazu |
|---|---|---|
| Key storage | Tajemství nejsou dostupná neautorizované komponentě | Lokální artefakt, storage inspection |
| Signing | UI a signer používají stejná data | Porovnání payloadů |
| Chain binding | Podpis nelze nechtěně přenést do jiné domény/sítě | Testovací podpis a verifikace |
| dApp session | Session má minimální oprávnění | Session state a method matrix |
| Recovery | Recovery respektuje threshold a cooldown | Testovací účet a audit log |
| Extension | Web page nemůže volat privilegované API bez validace | Sender/origin test |
| Smart account | Session key nepřekročí scope | Lokální fork a invariant test |

## 10. Evidence a bounty report

Zaznamenat název a verzi wallet aplikace; OS, browser a relevantní SDK verze; chain ID a adresy testovacích kontraktů; testovací účty a jejich role (bez privátních klíčů); přesný podpisový/request flow; UI screenshoty s redigovanými daty; transakční hash pouze z testovací sítě/forku; očekávané a skutečné chování; doložený dopad a limity; scope a relevantní policy.

Nikdy nezveřejňovat seed, private key, recovery secret nebo osobní data.

## 11. Primární zdroje

- [OWASP Web3 Wallet Security](https://wallet.owasp.org/)
- [OWASP Web3 Wallet Security Testing Guide](https://github.com/OWASP/www-project-web3-wallet-security)
- [WalletConnect Documentation](https://docs.walletconnect.network/)
- [Ethereum JSON-RPC Documentation](https://ethereum.org/en/developers/docs/apis/json-rpc/)
- [EIP-712](https://eips.ethereum.org/EIPS/eip-712)
- [ERC-4337](https://eips.ethereum.org/EIPS/eip-4337)
- [OWASP MASVS](https://mas.owasp.org/MASVS/)

> Standardy, SDK a wallet implementace se vyvíjejí. Před testem zaznamenat přesnou verzi a ověřit aktuální scope programu.
