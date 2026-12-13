# Återskapa raderad data

Praktiskt utbildningsprojekt genomfört på MacBook Pro (2022) med PhotoRec 7.2. Fem filer extraherades från en virtuell FAT16-disk efter radering av sju syntetiska testfiler.

## Säker labbmetod på Mac

Använd en ny virtuell disk i Skivverktyg (Arkiv → Ny avbild → Tom avbild). Välj ett unikt namn, cirka 64–128 MiB, MS-DOS (FAT) och läs-/skrivbar avbild. Använd aldrig en fysisk disk eller en befintlig avbild. Ingen `dd` eller fysisk formatering behövs.

1. Skapa testfiler i en ny lokal mapp med kommandot nedan. Behåll manifestet utanför avbilden.
2. Kopiera endast testfilerna (inte manifestet) till den monterade virtuella volymen. Radera testfilerna där och töm endast volymens testfiler ur papperskorgen; undvik att tömma privata filer. Om detta inte kan göras säkert, avbryt.
3. Mata ut avbilden. Skapa en rå kopia med Skivverktygets konverteringsfunktion om verktyget stödjer formatet, eller använd ett publikt utbildningsdataset med dokumenterad filtyp. En DMG är inte nödvändigtvis en rå diskavbild.
4. Beräkna SHA-256 för avbilden, analysera en kopia med PhotoRec om formatet stöds och spara återställda filer i en separat mapp utanför avbilden. Autopsy kan användas i en kompatibel testmiljö.
5. Jämför återställda filer med manifestet och fyll i RESULTAT.md. Kontrollera avbildens hash igen.

```bash
python3 -m pip install pillow
python3 src/skapa_testfiler.py testfiler/
# Efter återställning till aterskapat/:
python3 src/verifiera.py testfiler/manifest.csv aterskapat/
```

## Praktisk verifiering och utvärdering

Tre JPEG och två PDF extraherades. Inga TXT-filer återställdes. Fem av fem extraherade filer matchade regenererade referenser i en kompletterande hashkontroll i separat testmiljö. Kontroll mot originalmanifest och avbildens hash efter analys återstår.

Se [fullständig resultatrapport](RESULTAT.md) för metod, hashvärden och begränsningar.
