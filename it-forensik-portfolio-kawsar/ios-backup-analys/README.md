# iOS Backup-analys

Ett projekt där jag undersöker hur data i en iPhone-säkerhetskopia är strukturerad och hur den kan analyseras med Python och SQL, utan att bevismaterialet ändras. Projektet visar grunderna i mobilforensik: att hitta rätt databas, läsa den skrivskyddat, verifiera integriteten med hashvärden och presentera resultatet som en tidslinje.

Jag har arbetat med det syntetiska meddelandeflödet på min egen dator. Resultat och slutsatser finns i [RESULTAT.md](RESULTAT.md).

> **Integritet:** projektet använder endast en **påhittad** säkerhetskopia som skapas av `demo/skapa_demodata.py`. Inga riktiga meddelanden, kontakter eller telefonnummer förekommer.

## Hur en iOS-säkerhetskopia är uppbyggd

Filerna i en iPhone-säkerhetskopia har inga läsbara namn. Varje fil sparas under ett hashvärde (SHA-1 av `domän-sökväg`) i en undermapp som heter som hashvärdets två första tecken. Databasen **`Manifest.db`** kopplar hashvärdet till den ursprungliga sökvägen.

| Artefakt | Domän och sökväg | Fil-ID i säkerhetskopian |
|---|---|---|
| Meddelanden | `HomeDomain` / `Library/SMS/sms.db` | `3d0d7e5fb2ce288813306e4d4636395e047a3d28` |
| Samtalshistorik | `HomeDomain` / `Library/CallHistoryDB/CallHistory.storedata` | `5a4935c78a5255723f707230a451d79c540d2741` |

## Projektets delar

| Fil | Vad den gör |
|---|---|
| `demo/skapa_demodata.py` | Skapar en påhittad säkerhetskopia med en förenklad struktur modellerad efter en riktig |
| `src/hitta_filer.py` | Söker i `Manifest.db` och visar vilken fil ett hashnamn motsvarar |
| `src/analysera_sms.py` | Läser `sms.db` skrivskyddat, kontrollerar SHA-256 före och efter och exporterar en tidslinje till CSV |
| `src/fragor.sql` | SQL-frågor för meddelanden och samtalshistorik |

## Användning

```bash
python demo/skapa_demodata.py
python src/hitta_filer.py demo/backup sms.db
python src/analysera_sms.py demo/backup -o meddelanden.csv

sqlite3 -readonly demo/backup/3d/3d*      # egna SQL-frågor i läsläge
shasum -a 256 demo/backup/3d/3d*          # kontrollera hashvärdet
```

## Tidsstämplar i iOS

I projektets demodata räknas meddelandetid i **nanosekunder sedan 1 januari 2001**. Andra versioner kan använda andra enheter. Omräkning till läsbar lokal tid:

```sql
datetime(date / 1000000000 + 978307200, 'unixepoch', 'localtime')
```

`978307200` är antalet sekunder mellan 1970-01-01 och 2001-01-01.

## Forensiska principer

- **Skrivskyddad åtkomst:** databasen öppnas med `mode=ro` i Python och `-readonly` i SQLite.
- **Hashvärden:** Identiska SHA-256-värden före och efter analysen stöder att den kontrollerade filens innehåll är oförändrat.
- **Spårbarhet:** filen identifieras via `Manifest.db`, inte genom att gissa.
- **Dokumentation:** varje steg beskrivs så att analysen kan upprepas.

## Begränsningar

- Endast syntetiska data har analyserats. En riktig säkerhetskopia innehåller fler tabeller och mer komplex data.
- SQL-frågorna för samtalshistorik (`ZCALLRECORD`) är förberedda men inte testade, eftersom demodatan bara innehåller meddelanden.
- Krypterade säkerhetskopior kräver lösenordet, och en säkerhetskopia innehåller inte allt som finns på telefonen.
- Databasstrukturen kan ändras mellan iOS-versioner.
