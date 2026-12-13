"""Skapar PÅHITTADE exempelfiler att testa verktyget mot.

  bild_borlange.jpg   bild med EXIF-tid, kamera och GPS (påhittad position i Borlänge)
  bild_utan_gps.jpg   bild med EXIF-tid men utan GPS
  dold_bild.txt       en JPEG som döpts om till .txt (ska flaggas)
  anteckning.txt      vanlig textfil
"""
import sys
from pathlib import Path

from PIL import Image


def gps_dms(decimal: float):
    grader = int(decimal)
    minuter_f = (decimal - grader) * 60
    minuter = int(minuter_f)
    sekunder = round((minuter_f - minuter) * 60, 2)
    return (float(grader), float(minuter), float(sekunder))


def spara_bild(sokvag: Path, farg, tid: str, gps=None) -> None:
    bild = Image.new("RGB", (320, 240), farg)
    exif = Image.Exif()
    exif[0x010F] = "Apple"            # Make
    exif[0x0110] = "iPhone 15"        # Model
    exif[0x0131] = "Demo 1.0"         # Software
    exif.get_ifd(0x8769)[0x9003] = tid  # DateTimeOriginal
    if gps:
        lat, lon = gps
        g = exif.get_ifd(0x8825)
        g[1], g[2] = "N", gps_dms(lat)  # GPSLatitudeRef, GPSLatitude
        g[3], g[4] = "E", gps_dms(lon)  # GPSLongitudeRef, GPSLongitude
    bild.save(sokvag, format="JPEG", exif=exif)


def main(mapp: Path) -> None:
    mapp.mkdir(parents=True, exist_ok=True)
    spara_bild(mapp / "bild_borlange.jpg", (60, 120, 200), "2026:12:01 14:32:10", (60.4858, 15.4371))
    spara_bild(mapp / "bild_utan_gps.jpg", (200, 120, 60), "2026:12:03 09:05:44")
    spara_bild(mapp / "dold_bild.txt", (90, 160, 90), "2026:12:02 21:17:03")
    (mapp / "anteckning.txt").write_text("En vanlig textfil.\n", encoding="utf-8")
    print(f"Exempelfiler skapade i {mapp}")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "exempelfiler"))
