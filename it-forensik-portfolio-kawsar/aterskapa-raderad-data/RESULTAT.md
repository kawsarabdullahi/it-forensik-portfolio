# Praktisk verifiering och utvärdering

## Lokal undersökning – 13 december 2026

- Värddator: MacBook Pro (2022), macOS (Darwin 24.6.0, arm64 enligt PhotoRec-rapporten).
- Verktyg: PhotoRec 7.2, hdiutil och SHA-256.
- Underlag: virtuell FAT16-diskavbild, 64 MiB, med sju syntetiska testfiler.

Sju testfiler kopierades till den virtuella disken TESTUSB och raderades. Diskavbilden avmonterades och en arbetskopia skapades. SHA-256 för originalavbilden och arbetskopian var identiskt före analys enligt terminalutskriften. PhotoRec undersökte det oallokerade utrymmet (Free) och sparade fem filer utanför avbilden.

| Filtyp | Ursprungligt antal | Extraherade filer |
|---|---:|---:|
| JPEG | 3 | 3 |
| PDF | 2 | 2 |
| TXT | 2 | 0 |
| Totalt | 7 | 5 |

Preliminärt antal extraherade filer: 5/7 (71,4 %). Detta är inte i sig bevis på identiskt innehåll.

## Kompletterande hashkontroll

En separat kontroll med ChatGPT beräknade SHA-256 för de fem uppladdade filerna och jämförde med testfiler som genererades på nytt från projektets befintliga generator i en separat Pythonmiljö. **5 av 5** matchade de regenererade referensfilerna. Originalmanifestet från MacBook har inte tillhandahållits; regenererade JPEG-filer kan bero på versionen av Pillow/JPEG-biblioteket. Resultatet ska därför inte beskrivas som en kontroll mot det ursprungliga manifestet.

| Extraherad fil | Byte | Match mot regenererad referens |
|---|---:|---|
| `f0000309.jpg` | 5430 | bild_1.jpg |
| `f0000321.jpg` | 5430 | bild_2.jpg |
| `f0000333.jpg` | 5430 | bild_3.jpg |
| `f0000345.pdf` | 588 | rapport_1.pdf |
| `f0000349.pdf` | 588 | rapport_2.pdf |

Fullständiga hashvärden finns i [hashjämförelsen](testresultat/hashjamforelse.csv) och [regenererat manifest](testresultat/regenererat_manifest.csv). [PhotoRec-rapporten](testresultat/report_anonymiserad.xml) är anonymiserad (värdnamn, UID och privat sökväg borttagna). Endast filer som matchar regenererat syntetiskt innehåll inkluderas i portfolion.

## Utvärdering och begränsningar

PhotoRec extraherade JPEG- och PDF-filer men inga TXT-filer i denna körning. En möjlig förklaring är avsaknad av tydliga filsignaturer för vanlig text; orsaken är inte fastställd. Filkarvning kan förlora originalfilnamn och filsystemsmetadata. Hashkontroll mot originalmanifestet och kontroll av diskavbildens hash efter analys återstår. Ingen Autopsy-körning har verifierats.

Jag genomförde den lokala återställningen på min MacBook. Den kompletterande hashkontrollen ovan utfördes separat och är inte en egen lokal körning.
