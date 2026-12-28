# IT-forensik – portfolio

[![Tester och säkerhetsskanning](https://github.com/kawsarabdullahi/it-forensik-portfolio/actions/workflows/ci.yml/badge.svg)](https://github.com/kawsarabdullahi/it-forensik-portfolio/actions/workflows/ci.yml)

**Kawsar Abdullahi** · Kandidatexamen i informatik (systemvetenskap), Högskolan Dalarna · Cisco CCNA: Introduction to Networks

Jag arbetar med identitetskontroll och dokumentgranskning i offentlig sektor och har utbildning i dokumentteknik, bland annat att upptäcka förfalskade och manipulerade handlingar. Den här portfolion visar hur jag bygger vidare på det mot **digital forensik**: att undersöka digitala spår metodiskt, verifiera resultat och tolka dem källkritiskt.

## Projekt

| Projekt | Vad det visar | Status |
|---|---|---|
| [Forensiskt metadataverktyg](forensiskt-metadataverktyg/) | Python, hashvärden (SHA-256), filsignaturer, EXIF- och GPS-analys, tidslinje, automatiska tester | Genomfört och testat på egen dator, december 2026 |
| [iOS Backup-analys](ios-backup-analys/) | Mobilforensik, iPhone-säkerhetskopians struktur, SQL (`JOIN`, `GROUP BY`, `LIKE`), skrivskyddad analys, hashkontroll | Genomfört på syntetiska data på egen dator, december 2026 |
| [Återskapa raderad data](aterskapa-raderad-data/) | PhotoRec, FAT16, diskavbilder, filkarvning och SHA-256 | Genomfört på egen dator, december 2026: 5 av 7 testfiler återskapade, alla 5 identiska med originalen |
| [Säkerhetsgranskning av webbapplikation](sakerhetsgranskning-webbapp/) | Attacktest mot API, behörighet och JWT, hemligheter i kod, `npm audit`, `gitleaks`, åtgärd och verifiering | Genomfört på egen dator, december 2026: 7 av 7 attacker lyckades före åtgärd och 0 av 7 efter |

### Höjdpunkter från metadataverktyget

- **Avslöjade en dold fil.** Verktyget identifierar filtyp utifrån filens signatur (`FF D8 FF`), inte utifrån namnet, och flaggade en bild som döpts om till `.txt`.
- **Vidareutvecklade koden.** Jag ändrade verktyget så att tidsstämplar visas i lokal tid med tidszon (`+0100`), eftersom en tid utan tidszon kan misstolkas i en utredning. Ändringen verifierades med automatiska tester.
- **Undersökte skillnader i bildmetadata.** Vid analys av egna bilder såg jag att vissa saknade kamerauppgifter och GPS och hade tidsstämplar inom några sekunder. Bildernas kända överföringshistorik omfattade sociala medier och AirDrop. Metadata i sig fastställer inte bildens ursprung. Kamerabilder visade däremot telefonmodell, iOS-version och GPS.
- **Felsökte metodiskt.** En felaktig sökväg gav en tom tidslinje. Det visade behovet av tydligare felhantering: ett forensiskt verktyg ska aldrig misslyckas tyst.

Detaljerade resultat finns i [RESULTAT.md](forensiskt-metadataverktyg/RESULTAT.md).

### Höjdpunkter från iOS Backup-analys

- **Förstod säkerhetskopians struktur.** I den modellerade säkerhetskopian används hashbaserade fil-ID:n. Jag identifierade meddelandedatabasen via `Manifest.db`.
- **Kontrollerade databasfilens integritet.** Databasen öppnades skrivskyddat, och enligt resultatrapporten var SHA-256 för databasfilen identiskt före och efter analysen.
- **Skrev egna SQL-frågor.** Antal meddelanden per kontakt med `JOIN` och `GROUP BY`, innehållssökning med `LIKE` och omräkning av iOS-tid (nanosekunder sedan 2001) till lokal tid.
- **Tolkade mönster.** En kontakt skickade bara SMS med kod och leveransbesked, vilket tyder på en automatisk avsändare.

Detaljerade resultat finns i [RESULTAT.md](ios-backup-analys/RESULTAT.md).

### Höjdpunkter från filåterställning

- **Återskapade raderade filer.** Sju syntetiska testfiler raderades från en virtuell FAT16-disk. PhotoRec återskapade fem av dem (tre JPEG och två PDF) från diskens lediga utrymme.
- **Bevisade att filerna var identiska.** Med mitt verifieringsskript jämförde jag SHA-256 mot originalmanifestet: alla fem återskapade filer var identiska med originalen, trots att filnamnen gått förlorade.
- **Bevisade att avbilden var orörd.** Analysen gjordes på en arbetskopia. SHA-256 för originalavbilden och arbetskopian var identiskt före analysen och vid kontroll sex dagar senare.
- **Upptäckte hur lätt bevis påverkas.** macOS skapade automatiskt mappen `.fseventsd` på disken när den monterades, och filen `.DS_Store` när en mapp öppnades i Finder. Det visar varför skrivskydd är grundläggande i forensiskt arbete.

Detaljerade resultat finns i [RESULTAT.md](aterskapa-raderad-data/RESULTAT.md).

### Höjdpunkter från säkerhetsgranskningen

- **Hittade kritiska brister i vårt eget grupprojekt.** Utan att logga in gick det att ta bort användare, skapa ett eget admin-konto och återställa hela databasen.
- **Bevisade bristerna med attacktest.** Ett skript med sju attacker kördes mot en lokal kopia. Alla sju lyckades.
- **Åtgärdade och verifierade.** Signerade inloggningstoken (JWT), behörighetskontroll på servern och lösenord flyttade ur koden. Efter åtgärderna stoppades alla sju attacker, medan en behörig administratör fortfarande kunde använda appen. Sårbarheterna i beroenden minskade från 34 till 6, och ingen kritisk finns kvar.
- **Upptäckte att verktyg inte räcker.** `gitleaks` missade databaslösenordet, men en manuell sökning hittade det.

Detaljerad rapport finns i [README.md](sakerhetsgranskning-webbapp/README.md).

## Automatiska tester och säkerhetsskanning (CI)

Portfolion har en CI-pipeline i GitHub Actions ([ci.yml](../.github/workflows/ci.yml)) som körs automatiskt vid varje ändring:

| Steg | Verktyg | Vad det kontrollerar |
|---|---|---|
| Automatiska tester | pytest | Att metadataverktyget ger rätt resultat |
| Statisk säkerhetsanalys | Bandit | Osäkra mönster i Python-koden |
| Sårbarhetskontroll av beroenden | pip-audit | Kända sårbarheter (CVE) i de bibliotek som används |
| Sårbarhetskontroll av webbappen | npm audit | Kritiska sårbarheter i webbappens beroenden |
| Attacktest | eget skript | Att alla sju attacker mot webbappen stoppas |

**Så hanterade jag fynden:**

- **Bandit hittade två fynd med hög allvarlighetsgrad** (B324, svaga hashfunktioner): MD5 i metadataverktyget och SHA-1 i demodatan för iOS-projektet. Hashvärdena används för identifiering och jämförelse, inte för kryptografiskt skydd (SHA-1 krävs dessutom för att efterlikna iOS fil-ID:n). Jag åtgärdade fynden genom att ange `usedforsecurity=False`, vilket gör syftet tydligt i koden. Verifieringen av filintegritet görs med SHA-256.
- **pip-audit hittade en känd sårbarhet i Pillow** (CVE-2026-137940, krasch i `ImageMath` via manipulerade TIFF-filer). Ingen rättad version fanns ännu. Jag riskbedömde fyndet: en sökning i koden visade att `ImageMath` inte används och att verktygen inte läser TIFF-filer. Sårbarheten undantas därför i pipelinen med en dokumenterad motivering, och undantaget tas bort när en rättad version släpps.

Arbetsgången följer principen *skanna, åtgärda, riskbedöm, dokumentera och verifiera*: samma kontroller kördes först lokalt och körs nu automatiskt.

## Grupprojekt från utbildningen

**Office Presence Tracking System** för Sogeti, i kursen Projektbaserad systemutveckling (Högskolan Dalarna, våren 2026). Gruppens repo: [github.com/ubaxx/sogeti-presence-hub](https://github.com/ubaxx/sogeti-presence-hub)

Sex studenter utvecklade ett närvarosystem integrerat i Microsoft Teams. Systemet visar i realtid vem som är på kontoret, vilket är viktigt för säkerheten vid en utrymning, och har rollbaserad åtkomst för administratörer. Det byggdes med React/TypeScript, .NET, Firebase Firestore och SignalR.

- **Mitt huvudansvar var realtidsfunktionen med SignalR**, som gör att alla användare ser statusändringar direkt ([klientkoden för realtidsanslutningen](https://github.com/ubaxx/sogeti-presence-hub/blob/main/src/services/signalrPresence.ts)).
- **Felsökte över hela systemet.** Ibland uppdaterades data i backend utan att synas i frontend. Jag löste det genom att följa hur data rörde sig mellan frontend, backend och kommunikationslagret, i stället för att felsöka delarna var för sig.
- **Arbetade med otydliga krav.** Vi tolkade själva kundens behov, prioriterade funktioner och hanterade nya önskemål under arbetets gång. Vi satte också en intern deadline fyra dagar före den riktiga.
- **Lärdom:** testa integrationen tidigt och dokumentera beslut löpande.

## Arbetssätt

1. **Arbeta på en kopia** och verifiera med hashvärden att originalet inte ändras.
2. **Formulera en hypotes** utifrån det data visar, och kontrollera den.
3. **Dokumentera** varje steg så att någon annan kan upprepa det.
4. **Tolka källkritiskt.** Metadata är en ledtråd, inte ett bevis i sig.

## Kompetenser som visas

Python · SQL och SQLite · Terminal (zsh/bash) · Virtuella Python-miljöer · pytest · Git och GitHub · CI/CD (GitHub Actions) · Säkerhetsskanning (Bandit, pip-audit) · Sårbarhetshantering · Säkerhetstestning av API · Autentisering och behörighet (JWT) · Node.js och Express · Hashfunktioner · Filsignaturer · EXIF och GPS · iOS-säkerhetskopior · Diskavbilder (hdiutil) · Filkarvning (PhotoRec) · Filsystem (FAT16) · Skrivskyddad analys · Felsökning · Teknisk dokumentation · Realtidskommunikation (SignalR) · React och TypeScript · Grupparbete med extern kund

## Integritet

Endast syntetiska testfiler och påhittade demodata publiceras. Analysen av egna bilder gjordes lokalt, och inga bilder, koordinater eller resultatfiler från den analysen finns här.

## Utveckling och metodstöd

Detta är min egen studieportfolio inom IT-forensik. Jag har genomfört alla praktiska övningar på min MacBook Pro (2022): kört och testat verktygen, gjort analyserna, felsökt och verifierat resultaten med hashvärden. AI-verktyg har använts för att ta fram den första versionen av koden och dokumentationen samt som stöd under arbetet. Alla resultat som redovisas kommer från mina egna körningar.
