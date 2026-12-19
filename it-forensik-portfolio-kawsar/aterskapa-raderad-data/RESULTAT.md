# Egen körning och resultat

**Experimentet genomfört:** 2026-12-13
**Verifiering och kontroll av avbilden:** 2026-12-19
**Miljö:** MacBook Pro (2022), macOS (Darwin 24.6.0, arm64), PhotoRec 7.2, Python 3.12.7, `hdiutil`, `shasum`

## 1. Facit

Sju syntetiska testfiler skapades, och deras SHA-256 sparades i ett manifest utanför den virtuella disken ([originalmanifest.csv](testresultat/originalmanifest.csv)).

| Fil | Byte | SHA-256 (början) |
|---|---:|---|
| anteckning_1.txt | 43 | `45eea648` |
| anteckning_2.txt | 2200 | `c9c179c4` |
| bild_1.jpg | 5430 | `0654cd51` |
| bild_2.jpg | 5430 | `5aaf9838` |
| bild_3.jpg | 5430 | `560099d1` |
| rapport_1.pdf | 588 | `da201b81` |
| rapport_2.pdf | 588 | `8110ddf1` |

## 2. Virtuell disk, radering och säkring

- En virtuell FAT16-disk på 64 MiB (`TESTUSB`) skapades med `hdiutil` och monterades.
- De sju filerna kopierades till disken med `cp -X`, kontrollerades med `ls -la`, raderades med `rm` och disken matades ut.
- En arbetskopia skapades. SHA-256 var identiskt för original och kopia:

```text
0f17006373e8851ab1a87c285e1b1aace2bf05748f6a2bcc82341b7fe3e5570d  usb.dmg
0f17006373e8851ab1a87c285e1b1aace2bf05748f6a2bcc82341b7fe3e5570d  usb_arbetskopia.dmg
```

## 3. Filkarvning med PhotoRec

PhotoRec kördes mot **arbetskopian**, som öppnades i läsläge (`RO`). Verktyget identifierade filsystemet som **FAT16** med volymnamnet `TESTUSB`. Sökningen gjordes i det lediga utrymmet (`Free`).

| Filtyp | Raderade | Återskapade |
|---|---:|---:|
| JPEG | 3 | 3 |
| PDF | 2 | 2 |
| TXT | 2 | 0 |
| **Totalt** | **7** | **5** |

PhotoRecs rapport ([report_anonymiserad.xml](testresultat/report_anonymiserad.xml)) visar var på disken varje fil låg. Filerna låg i följd från byte 158 208, och varje JPEG-fil (5 430 byte) upptog tre kluster om 2 048 byte.

## 4. Verifiering mot originalmanifestet

```text
python src/verifiera.py ~/Desktop/lab3/testfiler/manifest.csv ~/Documents/fil.1

Originalfil            Status                 Återskapad som
anteckning_1.txt       ej identisk/saknas     -
anteckning_2.txt       ej identisk/saknas     -
bild_1.jpg             IDENTISK (SHA-256)     f0000309.jpg
bild_2.jpg             IDENTISK (SHA-256)     f0000321.jpg
bild_3.jpg             IDENTISK (SHA-256)     f0000333.jpg
rapport_1.pdf          IDENTISK (SHA-256)     f0000345.pdf
rapport_2.pdf          IDENTISK (SHA-256)     f0000349.pdf

5 av 7 filer återskapade med identiskt hashvärde.
```

Jag kontrollerade också hashvärdena manuellt med `shasum -a 256` och jämförde dem rad för rad med manifestet. Se [hashjamforelse.csv](testresultat/hashjamforelse.csv).

## 5. Integritet efter analysen

Sex dagar efter analysen var SHA-256 för båda avbilderna oförändrat:

```text
0f17006373e8851ab1a87c285e1b1aace2bf05748f6a2bcc82341b7fe3e5570d  usb.dmg
0f17006373e8851ab1a87c285e1b1aace2bf05748f6a2bcc82341b7fe3e5570d  usb_arbetskopia.dmg
```

**Slutsats:** fem av sju raderade filer återskapades, och alla fem var bitidentiska med originalen. Analysen ändrade inte bevismaterialet.

## 6. Iakttagelser

| Iakttagelse | Betydelse |
|---|---|
| macOS skapade automatiskt mappen `.fseventsd` på disken när den monterades | Bara att ansluta en enhet till en vanlig dator kan ändra den. Därför används skrivskydd (write blockers) i forensiskt arbete |
| macOS skapade filen `.DS_Store` när resultatmappen öppnades i Finder | Även att titta på en mapp kan lämna spår |
| Filnamnen försvann, och filerna fick namn som `f0000309.jpg` | Filkarvning återskapar innehållet men inte filsystemets metadata. Därför jämförs filer på hashvärde, inte på namn |
| TXT-filerna återskapades inte | Vanlig text saknar filsignatur och är svårare att karva. Den exakta orsaken i denna körning är inte fastställd |

## 7. Felsökning

| Problem | Orsak | Lösning |
|---|---|---|
| Manifestet verkade bara ha 5 rader | Terminal-fönstret ritades om och dolde rader | Kontrollerade med `wc -l` (8 rader) och `tail -n 2` |
| Verifieringen gav 0 av 7 | Sökvägen till de återskapade filerna fanns inte, eftersom mappen hade flyttats | Hittade filerna med `find` och körde verifieringen mot rätt mapp |

**Förbättringsförslag:** `verifiera.py` bör avbryta med ett tydligt felmeddelande om mappen inte finns, i stället för att rapportera 0 träffar. Samma brist fanns i metadataverktyget. Ett forensiskt verktyg ska aldrig misslyckas tyst.

## 8. Lärdomar

- Raderade filer finns kvar tills de skrivs över, och filkarvning kan återskapa dem utan filsystemet.
- Arbeta alltid på en verifierad kopia, och kontrollera hashvärdet före och efter.
- Hashvärden är ett objektivt sätt att bevisa att en återskapad fil är identisk med originalet.
- Operativsystemet skriver till enheter automatiskt, vilket är skälet till att skrivskydd används.
- Ett tomt resultat kan bero på fel indata. Kontrollera alltid sökvägar och verifiera resultatet på mer än ett sätt.
