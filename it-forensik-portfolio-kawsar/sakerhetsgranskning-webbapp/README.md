# Säkerhetsgranskning av webbapplikation

**Granskning, attacktest och åtgärder i vårt grupprojekt från kursen GIK2XK (Högskolan Dalarna).**

Applikationen är en e-handelsbutik med React i frontend och Node.js, Express och Sequelize i backend. Gruppen byggde den i kursen. I december 2026 granskade jag säkerheten i koden, testade bristerna mot en lokal kopia, åtgärdade dem och verifierade åtgärderna med samma tester.

> All testning gjordes lokalt på min egen dator mot en egen kopia av applikationen. Inga externa system testades.

## Sammanfattning

| | Före | Efter |
|---|---|---|
| Lyckade attacker (av 7) | **7** | **0** |
| Sårbarheter i beroenden (`npm audit`) | **34** (2 kritiska, 22 höga) | **6** (0 kritiska, 1 hög, 5 medel) |
| Lösenord i koden | 1 databaslösenord och 2 standardlösenord | Inga |

## Metod

1. **Statisk granskning:** jag läste koden för inloggning, behörighet och konfiguration.
2. **Automatisk skanning:** `npm audit` för kända sårbarheter i beroenden och `gitleaks` för hemligheter i koden.
3. **Attacktest:** ett skript ([testa_attacker.sh](kod/sakerhetstest/testa_attacker.sh)) skickar sju anrop som en angripare utan konto skulle kunna göra.
4. **Åtgärd:** varje brist rättades i koden.
5. **Verifiering:** samma skript kördes mot den åtgärdade versionen. Jag kontrollerade också att en behörig administratör fortfarande kan använda appen.

## Fynd och åtgärder

| # | Fynd | Risk | Åtgärd |
|---|---|---|---|
| 1 | **Behörighetskontroll saknades.** `requireAdmin` släppte igenom alla anrop, och de flesta routes hade ingen kontroll alls. Vem som helst kunde lista användare, ta bort användare och produkter och återställa databasen. | Kritisk | Varje route skyddas nu med `requireAuth`, `requireAdmin` eller `requireSelfOrAdmin`. Anrop utan behörighet får 401 eller 403. |
| 2 | **Identiteten styrdes av klienten.** Servern trodde på headern `X-User-Info`, så den som skrev `{"role":"admin"}` blev admin. | Kritisk | Inloggning ger en signerad JWT (HS256, giltig i 2 timmar). Servern verifierar signaturen och läser roll och id ur token, inte ur anropet. |
| 3 | **Vem som helst kunde skapa ett admin-konto.** `POST /users` tog emot fältet `role` och gav ett standardlösenord om inget angavs. | Kritisk | Endast admin får skapa konton. Lösenord på minst 12 tecken krävs och hashas, och fält som `role` och `id` kan inte ändras via anrop. |
| 4 | **Inloggning med valfritt lösenord.** För konton utan bcrypt-hash sparades det inskrivna lösenordet som nytt, och personen loggades in. | Hög | Den delen av koden är borttagen. Konton utan giltig hash nekas. |
| 5 | **Hårdkodade standardkonton** med lösenorden `Admin123` och `Customer123`, som dessutom återställdes vid varje start. | Hög | Borttagna. Ett administratörskonto skapas bara om `ADMIN_EMAIL` och `ADMIN_PASSWORD` sätts i miljön, och befintliga lösenord skrivs aldrig över. |
| 6 | **Databaslösenord i versionshanteringen** (`config/config.json`). | Hög | Filen är ersatt av `config.js`, som läser värden från miljövariabler. Ett exempel finns i `.env.example`, och `.env` ignoreras av Git. |
| 7 | **Lösenordshashen lämnades ut** av `GET /users/:id`. | Medel | Fältet `password` filtreras bort i databasfrågan. |
| 8 | **Sårbara beroenden:** 34 kända sårbarheter, varav 2 kritiska. | Hög | Beroendena är uppdaterade (bland annat bcrypt 6, sqlite3 6, nodemon 3), och `npm audit fix` är körd. |

## Resultat av attacktestet

| Attack | Original | Åtgärdad |
|---|---|---|
| 1. Lista alla användare utan inloggning | Lyckades | `401 Inloggning krävs` |
| 2. Ta bort en produkt utan inloggning | Lyckades | `401 Inloggning krävs` |
| 3. Låtsas vara admin med egen header | Lyckades | `401 Inloggning krävs` |
| 4. Skapa ett eget admin-konto | Lyckades | `401 Inloggning krävs` |
| 5. Logga in med `Admin123` | Lyckades | `401 Invalid email or password` |
| 6. Förfalskad token med gissad nyckel | Lyckades | `401 Inloggning krävs` |
| 7. Återställ hela databasen | Lyckades (HTTP 200) | `401 Inloggning krävs` |

En inloggad administratör kan fortfarande hämta användarlistan ([behorig_admin.txt](bevis/behorig_admin.txt)). Åtgärderna stoppar alltså angriparen utan att stoppa den som har behörighet.

Alla råa resultat finns i mappen [bevis](bevis/).

## Lärdomar

- **Verktyg räcker inte ensamma.** `gitleaks` hittade inte databaslösenordet ([gitleaks.txt](bevis/gitleaks.txt)). Verktyget letar främst efter mönster som liknar API-nycklar, och ett vanligt lösenord är för enkelt för att det ska reagera. En manuell sökning hittade det direkt ([manuell_sokning.txt](bevis/manuell_sokning.txt), där lösenordet är maskerat). Automatisk skanning och manuell granskning behövs båda.
- **Kontrollen måste ligga på servern.** I appen visades admin-knappar bara för admin, men servern kontrollerade ingenting. Allt som klienten skickar kan förfalskas.
- **Kod som skrivs för att "bara fungera" i en demo hamnar lätt kvar.** Kommentaren *"För demonstrationsändamål tillåter vi alla anrop"* fanns kvar i den inlämnade koden.

## Kvarstående risker

Sex sårbarheter i beroenden kvarstår. Ingen av dem är kritisk:

| Paket | Risk | Bedömning |
|---|---|---|
| `tar` (via `sqlite3`) | Hög | Används bara när paket installeras, inte när appen körs. Ingen rättad version finns ännu. |
| `minimatch` (via `nodemon`) | Medel | Utvecklingsverktyg som inte ingår i driften. |
| `uuid` (via `sequelize`) | Medel | Felet gäller ett anropsläge som Sequelize inte använder. Åtgärdas när Sequelize uppdaterar. |
| `validate.js` | Medel | Ingen rättad version finns. Bör på sikt ersättas med en underhållen valideringsmodul. |

**Fortsatt arbete:** begränsa antalet inloggningsförsök (rate limiting), lägg till säkerhetsheaders (till exempel med `helmet`) och byt ut `validate.js`.

Databaslösenordet ska betraktas som röjt, eftersom det har funnits i versionshanteringen, och bytas på alla ställen där det använts.

## Automatisk kontroll i CI

Pipelinen i GitHub Actions ([ci.yml](../../.github/workflows/ci.yml)) gör två saker vid varje ändring:

1. **Kontrollerar beroendena** med `npm audit`. Körningen stoppas om en kritisk sårbarhet dyker upp.
2. **Startar den åtgärdade servern och kör alla sju attacker** ([kontrollera.sh](kod/sakerhetstest/kontrollera.sh)). Om någon attack lyckas blir körningen röd.

Om någon senare råkar ta bort en behörighetskontroll upptäcks det alltså automatiskt.

## Köra lokalt

```bash
cd kod/backend
npm install
cp .env.example .env     # fyll i JWT_SECRET (openssl rand -hex 32) och ett eget admin-lösenord
npm start                # startar på porten i .env
bash ../sakerhetstest/testa_attacker.sh 5056
```

## Min roll

Applikationen byggdes av vår grupp i kursen. Säkerhetsgranskningen, attacktesterna, verifieringen och dokumentationen gjorde jag själv i december 2026, på min egen dator. AI-verktyg (Claude) användes som stöd för att ta fram åtgärderna i koden. Alla resultat kommer från mina egna körningar.
