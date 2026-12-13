# IT-forensik – portfolio

**Kawsar Abdullahi** · Kandidatexamen i informatik (systemvetenskap), Högskolan Dalarna · Cisco CCNA: Introduction to Networks

Jag arbetar med identitetskontroll och dokumentgranskning i offentlig sektor och har utbildning i dokumentteknik, bland annat att upptäcka förfalskade och manipulerade handlingar. Den här portfolion visar hur jag bygger vidare på det mot **digital forensik**: att undersöka digitala spår metodiskt, verifiera resultat och tolka dem källkritiskt.

## Projekt

| Projekt | Vad det visar | Status |
|---|---|---|
| [Forensiskt metadataverktyg](forensiskt-metadataverktyg/) | Python, hashvärden (SHA-256), filsignaturer, EXIF- och GPS-analys, tidslinje, automatiska tester | Genomfört och testat på egen dator, december 2026 |
| [iOS Backup-analys](ios-backup-analys/) | Mobilforensik, iPhone-säkerhetskopians struktur, SQL (`JOIN`, `GROUP BY`, `LIKE`), skrivskyddad analys, hashkontroll | Genomfört på syntetiska data på egen dator, december 2026 |
| [Återskapa raderad data](aterskapa-raderad-data/) | PhotoRec, FAT16, diskavbilder och SHA-256 | Lokalt genomfört: 5 av 7 testfiler extraherades; jämförelse mot originalmanifest återstår |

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

- Fem av sju syntetiska testfiler extraherades med PhotoRec på macOS.
- Samtliga fem matchade regenererade referensfiler vid kompletterande hashkontroll i separat testmiljö. Originalmanifest och hash efter analys återstår.
- Se [praktisk verifiering och utvärdering](aterskapa-raderad-data/RESULTAT.md).

## Arbetssätt

1. **Arbeta på en kopia** och verifiera med hashvärden att originalet inte ändras.
2. **Formulera en hypotes** utifrån det data visar, och kontrollera den.
3. **Dokumentera** varje steg så att någon annan kan upprepa det.
4. **Tolka källkritiskt.** Metadata är en ledtråd, inte ett bevis i sig.

## Kompetenser som visas

Python · SQL och SQLite · Terminal (zsh/bash) · Virtuella Python-miljöer · pytest · Git och GitHub · Hashfunktioner · Filsignaturer · EXIF och GPS · iOS-säkerhetskopior · Skrivskyddad analys · Felsökning · Teknisk dokumentation

## Integritet

Endast syntetiska testfiler och påhittade demodata publiceras. Analysen av egna bilder gjordes lokalt, och inga bilder, koordinater eller resultatfiler från den analysen finns här.

## Utveckling och metodstöd

Detta är min egen studieportfolio inom IT-forensik. Jag har genomfört praktiska övningar på min MacBook Pro (2022), kört och testat verktyg, arbetat med felsökning och dokumenterat resultaten. AI (Claude och ChatGPT) har använts för att ta fram den första versionen av koden och dokumentationen samt som stöd under arbetet. Lokala undersökningar och kompletterande kontroller i separat testmiljö redovisas var för sig i resultatrapporterna.
