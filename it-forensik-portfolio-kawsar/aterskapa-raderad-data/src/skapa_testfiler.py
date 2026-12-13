"""Skapar testfiler för experimentet och ett hashmanifest (SHA-256).

Användning:
  python3 skapa_testfiler.py testfiler/
Resultat:
  testfiler/*.txt, *.jpg, *.pdf   testfiler med känt innehåll
  testfiler/manifest.csv          filnamn, storlek och SHA-256 för varje fil
"""
import csv
import hashlib
import sys
from pathlib import Path


def sha256(fil: Path) -> str:
    h = hashlib.sha256()
    with fil.open("rb") as f:
        for block in iter(lambda: f.read(65536), b""):
            h.update(block)
    return h.hexdigest()


def minimal_pdf(text: str) -> bytes:
    """En liten giltig PDF med en rad text."""
    strom = f"BT /F1 18 Tf 72 720 Td ({text}) Tj ET".encode()
    objekt = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        b"/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length " + str(len(strom)).encode() + b" >>\nstream\n" + strom + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    ut = bytearray(b"%PDF-1.4\n")
    positioner = []
    for i, obj in enumerate(objekt, 1):
        positioner.append(len(ut))
        ut += f"{i} 0 obj\n".encode() + obj + b"\nendobj\n"
    xref = len(ut)
    ut += f"xref\n0 {len(objekt) + 1}\n0000000000 65535 f \n".encode()
    for pos in positioner:
        ut += f"{pos:010d} 00000 n \n".encode()
    ut += f"trailer\n<< /Size {len(objekt) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return bytes(ut)


def skapa(mapp: Path) -> None:
    mapp.mkdir(parents=True, exist_ok=True)
    (mapp / "anteckning_1.txt").write_text("Testfil 1 för återskapningsexperimentet.\n", encoding="utf-8")
    (mapp / "anteckning_2.txt").write_text("Testfil 2. " * 200, encoding="utf-8")
    (mapp / "rapport_1.pdf").write_bytes(minimal_pdf("Testrapport 1"))
    (mapp / "rapport_2.pdf").write_bytes(minimal_pdf("Testrapport 2"))
    try:
        from PIL import Image  # pip install pillow
        for i, farg in enumerate([(200, 40, 40), (40, 160, 60), (40, 80, 200)], 1):
            Image.new("RGB", (640, 480), farg).save(mapp / f"bild_{i}.jpg", quality=90)
    except ImportError:
        print("Pillow saknas, hoppar över JPG-filer (pip install pillow)")

    filer = sorted(f for f in mapp.iterdir() if f.is_file() and f.name != "manifest.csv")
    with (mapp / "manifest.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["filnamn", "storlek_byte", "sha256"])
        for fil in filer:
            w.writerow([fil.name, fil.stat().st_size, sha256(fil)])
    print(f"{len(filer)} testfiler och manifest.csv skapade i {mapp}")


if __name__ == "__main__":
    skapa(Path(sys.argv[1] if len(sys.argv) > 1 else "testfiler"))
