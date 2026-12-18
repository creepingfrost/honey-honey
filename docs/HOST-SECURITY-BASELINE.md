# Bezpečnost hostitele a bezpečný provoz honeynetu

## Základní rozhodnutí

Honeypot je záměrně vystavená služba. Je nutné předpokládat, že útočník může zneužít chybu v emulované službě, kontejneru, parseru logů nebo hostiteli. Proto nesmí běžet na stejném důvěryhodném PC a ve stejné síti jako osobní data.

Doporučené uspořádání:

    Internet
       |
    [Edge firewall / VPS firewall]
       |
    [Dedikovaný honeypot VPS/VM nebo izolovaná VLAN]
       | inbound: pouze decoy porty
       | outbound: deny by default
       |
    [Cowrie container]
       |
    [Pull-based export telemetrie]
       |
    [Privátní analytická stanice]

Analytická stanice nesmí být routovatelná z honeypot segmentu. Honeypot nesmí mít přístup do domácí LAN, NAS, tiskáren, pracovních stanic, router managementu ani Docker API hostitele.

## Co už projekt zajišťuje

- Výchozí bind na 127.0.0.1; CLI odmítá veřejný bind.
- Interní Docker bridge síť bez běžného odchozího přístupu kontejneru.
- Read-only root filesystem, odebrané Linux capabilities a no-new-privileges.
- Žádný Docker socket ani mount hostitelského root filesystemu.
- Limity RAM, CPU, PID a rotace Docker logů.

Tato opatření snižují riziko, ale nedokazují úplnou izolaci. Docker daemon a kernel zůstávají součástí důvěryhodné výpočetní základny.

## Proč honeypot neotevírat na běžném PC

Aktuální 127.0.0.1 je záměrný bezpečný default. Přesměrování portů na routeru, změna bindu na 0.0.0.0 nebo vypnutí firewallu by z něj udělaly veřejnou službu a zvýšily riziko pro celý počítač i síť.

Veřejný senzor patří na samostatný VPS nebo VM v oddělené VLAN s nezávislým edge firewallem. Veřejný deployment není povolen pouhou změnou .env; potřebuje vlastní threat model, síťová pravidla a ověřené oddělení.

## Windows host baseline

Skript scripts/windows-security-audit.ps1 nejprve pouze zjišťuje stav. Kontroluje Windows Firewall profily, Microsoft Defender, Secure Boot, BitLocker, RDP, SMB1 a přítomnost Dockeru.

### Audit bez změn

    pwsh -NoProfile -File .\scripts\windows-security-audit.ps1

JSON report vznikne v reports/windows-security-*.json.

### Volitelné bezpečné nastavení

Po přečtení výsledků lze jako správce spustit:

    pwsh -NoProfile -File .\scripts\windows-security-audit.ps1 -ApplySafeBaseline

Tato volba zapíná Windows Firewall pro všechny profily a povoluje vybrané ochranné funkce Defenderu (real-time, behavior monitoring, IOAV, PUA a cloud-delivered protection). Nezakládá žádná příchozí allow pravidla.

Na spravovaném/firemním zařízení nejprve ověřte organizační politiky. Skript záměrně nemění RDP, BitLocker, Secure Boot, SMB, síťové adaptéry ani Docker. U BitLockeru nejprve bezpečně uložte recovery key; jeho zapnutí není automatizováno. Pro náhled změn lze použít PowerShell -WhatIf.

## Síťová politika honeypotu

Na samostatném honeypot segmentu:

1. Z internetu povolte pouze porty decoy služeb, které skutečně potřebujete (například SSH/Telnet emulované Cowrie).
2. Veškerý odchozí provoz zakažte jako výchozí politiku. Výjimky dokumentujte; logy ideálně exportujte pull-based způsobem z důvěryhodné analytické stanice.
3. Zakažte routování do LAN, management VLAN, VPN klientských sítí a cloud metadata endpointů.
4. Nepřipojujte sdílené disky, SSH agenty, osobní certifikáty, browser profily, cloud credentials ani produkční tajemství.
5. Nepoužívejte Docker socket, privileged mode, host network, host PID namespace ani host filesystem mounts.
6. Správu provádějte přes samostatný management kanál s MFA a allowlistem zdrojových IP; nikdy přes veřejně dostupné administrační rozhraní.
7. Telemetrii považujte za nedůvěryhodný vstup. Parsujte ji s limity velikosti, počtu řádků a timeouty; reporty neotevírejte automaticky v aktivním obsahu.

## Jak udělat honeypot atraktivní, ale bezpečný

Atraktivita má být realistická, ne skutečně zranitelná:

- Věrohodné bannery, hostname, názvy služeb a konzistentní emulované prostředí.
- Decoy účty a realistická, ale syntetická adresářová struktura.
- Falešné konfigurační soubory a tokeny bez platnosti mimo honeypot.
- Reprezentativní, bezpečně emulované příkazy a realistické chybové hlášky.
- SSH a Telnet jako samostatně měřené vstupní vektory, pokud je veřejný deployment schválen.
- Detekce skenování, bruteforce, session behavior a opakovaných payloadů.
- Časová korelace událostí a deduplikace podle session/zdrojových metadat.
- Žádné skutečné osobní nebo produkční údaje.

Nepoužívejte skutečná hesla, cloudové klíče, interní IP adresy, skutečné dokumenty ani funkční přístupové údaje. Nepřidávejte malware, který by se mohl šířit nebo útočníkovi poskytl funkční pivot.

## Telemetrie a soukromí

Logy mohou obsahovat IP adresy, uživatelská jména a příkazy. Nastavte retenci, přístup jen pro správce, šifrování disku a zálohování. Reporty před sdílením redigujte. AI analytik dostává pouze minimalizovaná metadata; surové session artefakty se neposílají do cloudu.

## Akceptační kritéria před veřejným spuštěním

- [ ] Honeypot běží na dedikovaném VPS/VM nebo oddělené VLAN, ne na osobním PC.
- [ ] Z honeypot segmentu není dosažitelná LAN ani management síť.
- [ ] Egress je default-deny a ověřený testem.
- [ ] Firewall hostitele i edge firewall mají explicitní minimální pravidla.
- [ ] Žádný Docker socket, privileged mode ani citlivý host mount.
- [ ] Image verze je připnutá a aktualizace řízené; nepoužívejte nekontrolovaný floating tag pro dlouhodobý provoz.
- [ ] SSH správa je oddělená, chráněná MFA/allowlistem a není na veřejném decoy portu.
- [ ] Logy a reporty mají omezený přístup, retenci a zálohy.
- [ ] Je ověřen postup vypnutí senzoru a izolace při incidentu.
- [ ] Proběhl externí port scan a egress test z odděleného testovacího bodu.

## Incidentní postup

Při podezření na kompromitaci odpojte honeypot segment na edge firewallu, zachovejte diskové/logové artefakty, zaznamenejte čas a změny a následně host/VM obnovte z důvěryhodného image. Honeypot po kompromitaci nevracejte do provozu bez forenzního posouzení.

## Omezení

Auditní skript je lokální kontrolní pomůcka, ne certifikace ani kompletní hardening Windows. Skutečný stav závisí na edici Windows, hardwaru, Defender policy, centrální správě, síťové topologii a konfiguraci Dockeru. Výstup interpretujte v kontextu konkrétního stroje.
