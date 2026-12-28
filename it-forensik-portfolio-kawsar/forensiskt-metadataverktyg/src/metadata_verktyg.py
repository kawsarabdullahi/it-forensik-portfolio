"""Forensiskt metadataverktyg.

Går igenom en mapp och skapar för varje fil:
  * SHA-256 och MD5 (för att kunna bevisa att filen inte ändrats)
  * storlek och tidsstämplar från filsystemet
  * filtyp utifrån filsignatur ("magic bytes"), inte filändelse
  * EXIF-data från bilder: tagningstid, kamera och GPS-position
Resultatet blir en tidslinje i CSV-format, sorterad på tid.

Användning:
  python3 metadata_verktyg.py <mapp> -o tidslinje.csv
"""
import argparse
import csv
import hashlib
from datetime import datetime, timezone
from pathlib import Path

try:
    from PIL import Image
    from PIL.ExifTags import GPSTAGS, TAGS
except ImportError:  # verktyget fungerar utan Pillow, men utan EXIF
    Image = None

# Filsignaturer: de första byten avslöjar filtypen oavsett filändelse.
SIGNATURER = {
    b"\xFF\xD8\xFF": "JPEG",
    b"\x89PNG\r\n\x1a\n": "PNG",
    b"%PDF": "PDF",
    b"PK\x03\x04": "ZIP/DOCX/XLSX",
    b"GIF8": "GIF",
    b"SQLite format 3\x00": "SQLite",
}


def hashvarden(fil: Path) -> tuple[str, str]:
    sha, md5 = hashlib.sha256(), hashlib.md5(usedforsecurity=False)
    with fil.open("rb") as f:
        for block in iter(lambda: f.read(65536), b""):
            sha.update(block)
            md5.update(block)
    return sha.hexdigest(), md5.hexdigest()


def filtyp(fil: Path) -> str:
    with fil.open("rb") as f:
        borjan = f.read(16)
    for signatur, typ in SIGNATURER.items():
        if borjan.startswith(signatur):
            return typ
    return "okänd"


def dms_till_decimal(dms, riktning: str) -> float:
    """GPS lagras som grader, minuter och sekunder. Gör om till decimalgrader."""
    grader, minuter, sekunder = (float(x) for x in dms)
    varde = grader + minuter / 60 + sekunder / 3600
    return round(-varde if riktning in ("S", "W") else varde, 6)


def exif(fil: Path) -> dict:
    if Image is None:
        return {}
    try:
        with Image.open(fil) as bild:
            ra = bild.getexif()
    except Exception:
        return {}
    data = {TAGS.get(k, k): v for k, v in ra.items()}
    detaljer = ra.get_ifd(0x8769)  # Exif-IFD med tagningstid
    data.update({TAGS.get(k, k): v for k, v in detaljer.items()})

    tid = str(data.get("DateTimeOriginal") or data.get("DateTime", ""))
    # EXIF skriver datum som 2026:12:01, gör om till 2026-12-01 så att tidslinjen sorteras rätt.
    tid = tid.replace(":", "-", 2) if tid else ""
    ut = {
        "exif_tagningstid": tid,
        "exif_kamera": " ".join(str(data.get(k, "")) for k in ("Make", "Model")).strip(),
        "exif_programvara": data.get("Software", ""),
    }
    gps = {GPSTAGS.get(k, k): v for k, v in ra.get_ifd(0x8825).items()}
    if "GPSLatitude" in gps and "GPSLongitude" in gps:
        lat = dms_till_decimal(gps["GPSLatitude"], gps.get("GPSLatitudeRef", "N"))
        lon = dms_till_decimal(gps["GPSLongitude"], gps.get("GPSLongitudeRef", "E"))
        ut["gps_lat"], ut["gps_lon"] = lat, lon
        ut["karta"] = f"https://www.openstreetmap.org/?mlat={lat}&mlon={lon}"
    return ut


def iso(tidsstampel: float) -> str:
    return datetime.fromtimestamp(tidsstampel).astimezone().strftime("%Y-%m-%d %H:%M:%S %z")


def analysera(mapp: Path) -> list[dict]:
    rader = []
    for fil in sorted(p for p in mapp.rglob("*") if p.is_file()):
        st = fil.stat()
        sha, md5 = hashvarden(fil)
        typ = filtyp(fil)
        rad = {
            "fil": str(fil.relative_to(mapp)),
            "storlek_byte": st.st_size,
            "filtyp_signatur": typ,
            "andelse_stammer": _andelse_stammer(fil.suffix.lower(), typ),
            "andrad": iso(st.st_mtime),
            "sha256": sha,
            "md5": md5,
        }
        if typ in ("JPEG", "PNG"):
            rad.update(exif(fil))
        rader.append(rad)
    # Tidslinje: EXIF-tagningstid om den finns, annars senaste ändring.
    rader.sort(key=lambda r: r.get("exif_tagningstid") or r["andrad"])
    return rader


def _andelse_stammer(andelse: str, typ: str) -> str:
    """Flaggar filer vars ändelse inte matchar innehållet, till exempel en bild som döpts till .txt."""
    forvantat = {"JPEG": {".jpg", ".jpeg"}, "PNG": {".png"}, "PDF": {".pdf"}, "GIF": {".gif"},
                 "ZIP/DOCX/XLSX": {".zip", ".docx", ".xlsx", ".pptx"}, "SQLite": {".db", ".sqlite"}}
    if typ not in forvantat:
        return "-"
    return "ja" if andelse in forvantat[typ] else "NEJ"


KOLUMNER = ["fil", "filtyp_signatur", "andelse_stammer", "storlek_byte", "exif_tagningstid", "andrad",
            "exif_kamera", "exif_programvara", "gps_lat", "gps_lon", "karta", "sha256", "md5"]


def main() -> None:
    p = argparse.ArgumentParser(description="Skapa en forensisk tidslinje över filer i en mapp")
    p.add_argument("mapp", type=Path)
    p.add_argument("-o", "--ut", type=Path, default=Path("tidslinje.csv"))
    a = p.parse_args()

    rader = analysera(a.mapp)
    with a.ut.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=KOLUMNER, extrasaction="ignore")
        w.writeheader()
        w.writerows(rader)

    avvikande = [r["fil"] for r in rader if r["andelse_stammer"] == "NEJ"]
    med_gps = [r["fil"] for r in rader if "gps_lat" in r]
    print(f"{len(rader)} filer analyserade, tidslinje sparad i {a.ut}")
    print(f"Filer med GPS-position: {len(med_gps)}")
    if avvikande:
        print("VARNING, filändelsen stämmer inte med innehållet:", ", ".join(avvikande))


if __name__ == "__main__":
    main()
