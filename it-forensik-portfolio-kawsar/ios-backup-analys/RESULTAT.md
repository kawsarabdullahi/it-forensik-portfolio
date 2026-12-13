# Egen körning och resultat

**Datum:** 2026-12-13
**Miljö:** MacBook Pro (Apple Silicon), macOS, Python 3.12.7 i en virtuell miljö (venv), SQLite 3.45.3

## 1. Säkerhetskopians struktur

```text
demo/backup/
├── Manifest.db
└── 3d/
    └── 3d0d7e5fb2ce288813306e4d4636395e047a3d28
```

Filen i mappen `3d` har inget läsbart namn. Med `hitta_filer.py` identifierades den via `Manifest.db`:

```text
Domän        Sökväg               Fil-ID
HomeDomain   Library/SMS/sms.db   3d0d7e5fb2ce288813306e4d4636395e047a3d28
```

## 2. Integritet före analys

```text
shasum -a 256 demo/backup/3d/3d*
619dfa5f3b44815d50781574d8515effc82117daaa70ffae64f2a6586b86b76d
```

## 3. Export till tidslinje

```text
SHA-256 före analys:  619dfa5f3b44815d50781574d8515effc82117daaa70ffae64f2a6586b86b76d
SHA-256 efter analys: 619dfa5f3b44815d50781574d8515effc82117daaa70ffae64f2a6586b86b76d
Integritet: OK, filen är oförändrad
6 meddelanden exporterade till meddelanden.csv
```

| tid | riktning | kontakt | tjänst | text |
|---|---|---|---|---|
| 2026-12-01 17:02 | Mottaget | DEMO-KONTAKT-01 | iMessage | Hej! Ses vi kl 18? |
| 2026-12-01 17:05 | Skickat | DEMO-KONTAKT-01 | iMessage | Ja, vid stationen. |
| 2026-12-02 10:14 | Mottaget | DEMO-KONTAKT-02 | SMS | Din kod är 123456 |
| 2026-12-03 13:30 | Mottaget | DEMO-KONTAKT-01 | iMessage | Glöm inte boken |
| 2026-12-03 13:41 | Skickat | DEMO-KONTAKT-01 | iMessage | Tack, tar med den! |
| 2026-12-04 09:00 | Mottaget | DEMO-KONTAKT-02 | SMS | Paketet är levererat |

**Iakttagelser:**
- **Tidszon:** det första meddelandet är lagrat som 16:02 UTC men visas som 17:02 i svensk tid. En tid måste alltid tolkas med rätt tidszon.
- **Mönster:** kontakt 02 skickar bara SMS med en kod och ett leveransbesked, vilket i det fiktiva scenariot kan tolkas som en automatisk avsändare; avsändartypen är inte verifierad. Kontakt 01 har en dialog via iMessage åt båda hållen.

## 4. Egna SQL-frågor i läsläge

Databasen öppnades med `sqlite3 -readonly`.

**Antal meddelanden per kontakt (`JOIN` och `GROUP BY`):**

```text
kontakt          antal
DEMO-KONTAKT-01  4
DEMO-KONTAKT-02  2
```

**Sökning på innehåll (`LIKE`):**

```text
ROWID  text
3      Din kod är 123456
```

**Omräkning av iOS-tid till lokal tid:**

```text
tid                  text
2026-12-01 17:02:00  Hej! Ses vi kl 18?
2026-12-01 17:05:00  Ja, vid stationen.
2026-12-02 10:14:00  Din kod är 123456
2026-12-03 13:30:00  Glöm inte boken
2026-12-03 13:41:00  Tack, tar med den!
2026-12-04 09:00:00  Paketet är levererat
```

## 5. Integritet efter all analys

```text
shasum -a 256 demo/backup/3d/3d*
619dfa5f3b44815d50781574d8515effc82117daaa70ffae64f2a6586b86b76d
```

**Slutsats:** hashvärdet är identiskt före och efter både Python-analysen och de manuella SQL-frågorna. Detta stöder att innehållet i den kontrollerade databasfilen inte ändrades mellan mätningarna.

## 6. Felsökning under arbetet

| Problem | Orsak | Lösning |
|---|---|---|
| SQL-frågorna gav inget resultat | Flera rader klistrades in på en gång | Körde en rad i taget och väntade på `sqlite>` |
| `Parse error` vid `shasum` | Ett Terminal-kommando skrevs inne i SQLite, som är en egen miljö | Avslutade SQLite med `.quit` och körde kommandot i Terminal |

## 7. Lärdomar

- Hur en iPhone-säkerhetskopia är uppbyggd och hur `Manifest.db` kopplar hashnamn till riktiga sökvägar.
- Att öppna bevismaterial skrivskyddat och verifiera med hashvärden före och efter.
- Att koppla ihop tabeller med `JOIN`, gruppera med `GROUP BY` och söka med `LIKE`.
- Att demodatan använder nanosekunder sedan 2001 och att tiden måste räknas om till rätt tidszon.
- Att metadata som tjänst och kommunikationsmönster kan ge ledtrådar om en avsändare.

## Publicerad resultatfil

- [Exporterade syntetiska meddelanden](dokumentation/meddelanden.csv) från den uppladdade rapporten.
