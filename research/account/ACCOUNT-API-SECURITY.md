# Account & API Security – Testing Methodology

<p>
<img src="https://img.shields.io/badge/domain-identity%20%26%20API-7c3aed?style=for-the-badge" alt="Identity and API" />
<img src="https://img.shields.io/badge/focus-authn%20%7C%20authz%20%7C%20sessions-0ea5e9?style=for-the-badge" alt="Authentication authorization sessions" />
<img src="https://img.shields.io/badge/testing-owned%20test%20accounts-16a34a?style=for-the-badge" alt="Owned test accounts" />
<img src="https://img.shields.io/badge/status-research%20baseline-f59e0b?style=for-the-badge" alt="Research baseline" />
</p>

## 1. Rozsah

Account security zahrnuje celý životní cyklus identity: registraci, autentizaci, MFA, session, autorizaci, recovery, změnu citlivých údajů a deaktivaci účtu. API security navíc zahrnuje objektová a funkční oprávnění, tenant izolaci a limity operací.

Testovat výhradně s vlastními účty a syntetickými daty. Nezkoušet přístup k cizím účtům, credential stuffing, password spraying ani hromadné enumerace.

## 2. Threat model

### Aktiva
- Hesla a password reset secrets.
- MFA faktory a recovery codes.
- Session cookies a access/refresh tokens.
- OAuth authorization grants.
- Uživatelské a tenant objekty.
- Privilegované role.
- API keys a service credentials.
- Auditní a bezpečnostní události.

### Trust boundaries
- Browser/mobile client → API.
- Identity provider → relying party.
- User → tenant.
- User role → privileged operation.
- Frontend validation → server-side authorization.
- First-party service → third-party integration.

## 3. Authentication

Prověřit bezpečné ověření identity na serveru; konzistenci chybových stavů; MFA enrollment, challenge a removal; fallback a recovery flows; re-authentication před citlivou operací; rate limiting v povoleném rozsahu; password reset token entropy, expiraci a jednorázovost; bezpečné uložení hesel; ochranu proti session fixation.

Neprovádět testy s cizími hesly ani reálnými uživatelskými identitami.

## 4. Session lifecycle

Zmapovat vydání session po přihlášení; rotaci po změně oprávnění; expiraci a idle timeout; logout a server-side revokaci; refresh token rotation a reuse detection; cookie flags Secure, HttpOnly, SameSite, Path a Domain; storage tokenů v browser/mobile klientovi; chování při změně hesla, MFA a recovery.

Bezpečnostní invariant: odhlášená nebo revokovaná session nesmí dále autorizovat chráněné operace.

## 5. OAuth 2.0 a OpenID Connect

Pochopit rozdíl mezi OAuth (delegovaná autorizace) a OIDC (identitní vrstva). Kontrolovat přesnou shodu redirect URI; state a nonce; PKCE pro veřejné klienty; issuer a audience validation; podpis a algoritmus tokenu; expiraci a časové claims; authorization code reuse; zacházení s refresh tokeny; scope minimization; account linking a identity confusion; open redirect v navazujícím workflow.

Testovat s vlastním OAuth klientem a testovacími identitami. Nikdy nepoužívat tokeny jiných uživatelů.

## 6. Authorization, BOLA a IDOR

Autentizace odpovídá na otázku „kdo jsi“, autorizace „co smíš udělat“. U API ověřovat obě roviny.

### Testovací matice s vlastními účty
- User A vlastní objekt A.
- User B vlastní objekt B.
- Role Viewer a Editor mají odlišná oprávnění.
- Tenant X a Tenant Y mají oddělená syntetická data.

Pro každou operaci ověřit read, update, delete, export, list/search, nested resource access, bulk operations a admin-only functions.

Měnit pouze identifikátory vlastních testovacích objektů. Ověřit, že server kontroluje ownership a roli na každém endpointu, ne pouze v UI.

## 7. Business logic a stavové přechody

Mapovat workflow jako stavový automat. Příklady: registrace → ověření → aktivace; objednávka → platba → potvrzení → refund; pozvánka → přijetí → změna role; recovery request → čekací doba → schválení; export → vytvoření úlohy → stažení.

Testovat neplatné přechody, opakování operace, souběh a nesoulad mezi klientem a serverem. Používat pouze testovací objekty a sandbox platby.

## 8. MFA a recovery

Zkoumat MFA enrollment a potvrzení faktoru; změnu/odebrání faktoru; recovery codes a jejich jednorázovost; fallback mechanismy; re-authentication; cooldown a notifikace; session invalidation po recovery; account linking a změnu primární identity.

Zásadní invariant: slabší fallback nesmí bez další kontroly obejít silnější primární autentizaci.

## 9. API testovací postup

1. Získat aktuální OpenAPI/Swagger nebo inventuru endpointů.
2. Zmapovat metody, parametry, role a objekty.
3. Vytvořit testovací role a tenanty.
4. Zachytit baseline request/response.
5. Zapsat expected authorization matrix.
6. Ověřit server-side kontrolu u každé operace.
7. Zkontrolovat mass assignment a nadbytečná pole.
8. Ověřit rate limits v rozsahu povoleném programem.
9. Testovat bezpečné chybové stavy a konzistenci.
10. Zdokumentovat minimální reprodukci.

## 10. Evidence

Uložit endpoint a HTTP method; testovací role a vlastnictví syntetických objektů; redigované request/response; očekávanou a skutečnou autorizaci; relevantní session state bez tokenů; čas a verzi API; reprodukční kroky a negativní kontrolu; dopad a mitigaci.

## 11. Mitigace

Centralizovaná server-side authorization; deny-by-default a least privilege; object ownership checks; tenant isolation na datové vrstvě; krátké a rotované sessions/tokens; bezpečné recovery a MFA lifecycle; přísná OAuth/OIDC validace; audit citlivých operací; regresní testy pro role a stavové přechody.

## 12. Primární zdroje

- [OWASP API Security Top 10](https://owasp.org/www-project-api-security/)
- [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)
- [OWASP WSTG](https://owasp.org/www-project-web-security-testing-guide/)
- [OAuth 2.0 Security Best Current Practice – RFC 9700](https://www.rfc-editor.org/rfc/rfc9700)
- [OpenID Connect Core](https://openid.net/specs/openid-connect-core-1_0.html)
- [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/)
