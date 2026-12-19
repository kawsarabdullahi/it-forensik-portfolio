# Återskapa raderad data

Ett kontrollerat experiment där jag raderade filer från en virtuell USB-sticka, återskapade dem med det forensiska verktyget **PhotoRec** och bevisade med SHA-256 att de återskapade filerna var identiska med originalen.

**Resultat:** 5 av 7 raderade filer återskapades (3 JPEG och 2 PDF). Alla 5 var identiska med originalen. Diskavbilden var oförändrad efter analysen.

Genomfört på MacBook Pro (2022) med macOS, PhotoRec 7.2 och Python 3.12. Fullständig redovisning finns i [RESULTAT.md](RESULTAT.md).

## Varför går raderade filer att återskapa?

När en fil raderas tar filsystemet oftast bara bort **hänvisningen** till filen och markerar utrymmet som ledigt. Själva datan ligger kvar tills något annat skrivs över den. **Filkarvning** (file carving) letar efter filsignaturer i rådata, till exempel `FF D8 FF` för JPEG och `%PDF` för PDF, och kan därför återskapa filer utan filsystemets hjälp. Filnamnen går då förlorade, eftersom de lagras i filsystemet och inte i filen.

## Metod

```text
1. Facit      → skapa 7 testfiler och ett hashmanifest (SHA-256) utanför disken
2. Disk       → skapa en virtuell FAT16-disk på 64 MiB
3. Radera     → kopiera testfilerna till disken, radera dem och mata ut disken
4. Säkra      → gör en arbetskopia och kontrollera att SHA-256 är identiskt
5. Återskapa  → kör PhotoRec mot arbetskopian, i läsläge, i diskens lediga utrymme
6. Verifiera  → jämför återskapade filer med manifestet och kontrollera avbilden igen
```

### Kommandon (macOS)

```bash
# 1. Facit
python src/skapa_testfiler.py ~/Desktop/lab3/testfiler

# 2. Virtuell FAT16-disk utan partitionstabell
hdiutil create -size 64m -fs MS-DOS -volname TESTUSB -layout NONE ~/Desktop/lab3/usb.dmg
hdiutil attach ~/Desktop/lab3/usb.dmg

# 3. Kopiera (utan macOS-hjälpfiler), radera och mata ut
cp -X ~/Desktop/lab3/testfiler/*.txt ~/Desktop/lab3/testfiler/*.jpg ~/Desktop/lab3/testfiler/*.pdf /Volumes/TESTUSB/
rm /Volumes/TESTUSB/*.txt /Volumes/TESTUSB/*.jpg /Volumes/TESTUSB/*.pdf
hdiutil detach /Volumes/TESTUSB

# 4. Arbetskopia och hashkontroll
cp ~/Desktop/lab3/usb.dmg ~/Desktop/lab3/usb_arbetskopia.dmg
shasum -a 256 ~/Desktop/lab3/usb.dmg ~/Desktop/lab3/usb_arbetskopia.dmg

# 5. Filkarvning (Search → Other → Free)
photorec /log /d ~/Desktop/lab3/aterskapat/fil ~/Desktop/lab3/usb_arbetskopia.dmg

# 6. Verifiering
python src/verifiera.py ~/Desktop/lab3/testfiler/manifest.csv <mapp-med-återskapade-filer>
shasum -a 256 ~/Desktop/lab3/usb.dmg ~/Desktop/lab3/usb_arbetskopia.dmg
```

PhotoRec installeras med `brew install testdisk`.

## Projektets delar

| Fil | Innehåll |
|---|---|
| `src/skapa_testfiler.py` | Skapar testfilerna och hashmanifestet |
| `src/verifiera.py` | Jämför återskapade filer med manifestet på hashvärde, inte på filnamn |
| `testresultat/originalmanifest.csv` | Facit: filnamn, storlek och SHA-256 för de 7 originalfilerna |
| `testresultat/hashjamforelse.csv` | Vilken återskapad fil som motsvarar vilket original |
| `testresultat/aterstallda/` | De 5 filer som PhotoRec återskapade |
| `testresultat/report_anonymiserad.xml` | PhotoRecs rapport (DFXML) med var på disken varje fil låg |

Alla testfiler är syntetiska. Inga personuppgifter förekommer.
