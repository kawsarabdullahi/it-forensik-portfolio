"""Tester. Kör med: python3 -m pytest tests/"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import metadata_verktyg as mv  # noqa: E402
import skapa_exempelfiler  # noqa: E402


def test_kant_hashvarde(tmp_path):
    fil = tmp_path / "abc.txt"
    fil.write_bytes(b"abc")
    sha, md5 = mv.hashvarden(fil)
    assert sha == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    assert md5 == "900150983cd24fb0d6963f7d28e17f72"


def test_gps_omvandling():
    assert mv.dms_till_decimal((60.0, 29.0, 9.0), "N") == 60.485833
    assert mv.dms_till_decimal((15.0, 0.0, 0.0), "W") == -15.0


def test_hela_flodet(tmp_path):
    skapa_exempelfiler.main(tmp_path)
    rader = {r["fil"]: r for r in mv.analysera(tmp_path)}

    assert rader["dold_bild.txt"]["filtyp_signatur"] == "JPEG"
    assert rader["dold_bild.txt"]["andelse_stammer"] == "NEJ"
    assert rader["bild_borlange.jpg"]["gps_lat"] == 60.4858
    assert rader["bild_borlange.jpg"]["exif_kamera"] == "Apple iPhone 15"
    assert "gps_lat" not in rader["bild_utan_gps.jpg"]
    assert rader["bild_borlange.jpg"]["exif_tagningstid"] == "2026-12-01 14:32:10"
