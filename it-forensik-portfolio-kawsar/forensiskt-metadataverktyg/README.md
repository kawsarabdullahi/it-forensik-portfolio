# Forensiskt metadataverktyg

Ett kommandoradsverktyg i Python som går igenom en mapp och skapar en **forensisk tidslinje**: hashvärden, filtyp utifrån filsignatur, tidsstämplar och EXIF-data (tagningstid, kamera, programvara och GPS) för varje fil.

Jag har kört, testat, felsökt och vidareutvecklat verktyget på min egen dator, både på syntetiska testfiler och på egna bilder. Resultat och slutsatser finns i [RESULTAT.md](RESULTAT.md).

## Vad verktyget gör

| Funktion | Varför det är viktigt |
|---|---|
| **SHA-256 och MD5** för varje fil | Gör det möjligt att visa att en fil inte har ändrats och att jämföra mot kända hashvärden |
| **Filtyp utifrån signatur** (magic bytes) | Avslöjar filer som döpts om för att dölja innehållet, t.ex. en bild som heter `.txt` |
| **EXIF-tagningstid** | Visar den tagningstid som finns lagrad i bilden |
| **Kamera och programvara** | Kan visa telefonmodell och iOS-version, eller att uppgifterna saknas |
| **GPS-position** med kartlänk | Visar lagrad platsuppgift, om den finns |
| **Filsystemets tid i lokal tid med tidszon** | En tid utan tidszon kan misstolkas i en utredning |
| **Tidslinje i CSV** | Kan öppnas i Excel eller Numbers och sorteras eller filtreras |

## Användning

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt

python -m pytest -v tests/                              # automatiska tester
python src/skapa_exempelfiler.py exempelfiler           # syntetiska testfiler
python src/metadata_verktyg.py exempelfiler -o tidslinje.csv
```

Exempel på utdata från de syntetiska testfilerna:

```text
4 filer analyserade, tidslinje sparad i tidslinje.csv
Filer med GPS-position: 1
VARNING, filändelsen stämmer inte med innehållet: dold_bild.txt
```

| fil | filtyp (signatur) | ändelse stämmer | EXIF-tagningstid | kamera |
|---|---|---|---|---|
| bild_borlange.jpg | JPEG | ja | 2026-12-01 14:32:10 | Apple iPhone 15 |
| dold_bild.txt | JPEG | **NEJ** | 2026-12-02 21:17:03 | Apple iPhone 15 |
| bild_utan_gps.jpg | JPEG | ja | 2026-12-03 09:05:44 | Apple iPhone 15 |
| anteckning.txt | okänd | - | | |

Verktyget upptäcker att `dold_bild.txt` i själva verket är en JPEG-bild, eftersom filen börjar med signaturen `FF D8 FF`.

## Begränsningar och källkritik

- **EXIF kan ändras eller tas bort.** Appar som Instagram rensar ofta EXIF. EXIF är en ledtråd, inte ett bevis i sig.
- **Filsystemets tidsstämplar ändras** när filer kopieras eller exporteras. Därför ska analysen göras på en verifierad kopia.
- **EXIF-tid saknar ofta tidszon**, så den behöver tolkas i sitt sammanhang.
- **MD5 räcker inte för integritet** eftersom det finns kända kollisioner. SHA-256 används för att verifiera integriteten.
- **Känd brist:** om mappen inte finns skriver verktyget `0 filer analyserade` utan att varna. Se förbättringsförslag i [RESULTAT.md](RESULTAT.md).

## Integritet

Endast syntetiska testfiler ingår i projektet. Analysen av egna bilder gjordes lokalt, och inga privata bilder, koordinater eller fullständiga rårapporter från den analysen publiceras; endast en sammanfattning ingår.
