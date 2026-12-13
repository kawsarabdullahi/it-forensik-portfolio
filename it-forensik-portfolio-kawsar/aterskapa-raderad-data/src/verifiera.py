"""Jämför återskapade filer mot hashmanifestet.

Filnamn försvinner ofta vid filkarvning, så jämförelsen görs på hashvärde,
inte på namn.

Användning:
  python3 verifiera.py testfiler/manifest.csv aterskapat/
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


def main(manifest: Path, aterskapat: Path) -> None:
    with manifest.open(encoding="utf-8") as f:
        original = {rad["sha256"]: rad["filnamn"] for rad in csv.DictReader(f)}

    hittade: dict[str, Path] = {}
    for fil in aterskapat.rglob("*"):
        if fil.is_file():
            h = sha256(fil)
            if h in original:
                hittade[h] = fil

    print(f"{'Originalfil':<22} {'Status':<22} Återskapad som")
    for h, namn in sorted(original.items(), key=lambda x: x[1]):
        if h in hittade:
            print(f"{namn:<22} {'IDENTISK (SHA-256)':<22} {hittade[h].name}")
        else:
            print(f"{namn:<22} {'ej identisk/saknas':<22} -")
    print(f"\n{len(hittade)} av {len(original)} filer återskapade med identiskt hashvärde.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Användning: python3 verifiera.py <manifest.csv> <mapp-med-återskapade-filer>")
    main(Path(sys.argv[1]), Path(sys.argv[2]))
