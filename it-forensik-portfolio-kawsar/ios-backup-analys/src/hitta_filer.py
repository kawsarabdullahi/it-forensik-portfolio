"""Söker i en iOS-säkerhetskopias Manifest.db efter filer.

Användning:
  python3 hitta_filer.py <mapp-med-säkerhetskopia> <sökord>
Exempel:
  python3 hitta_filer.py demo/backup sms.db
"""
import argparse
import sqlite3
from pathlib import Path


def oppna_skrivskyddat(sokvag: Path) -> sqlite3.Connection:
    """Öppnar databasen i läsläge så att inget i bevismaterialet ändras."""
    return sqlite3.connect(f"file:{sokvag}?mode=ro", uri=True)


def sok(backup: Path, sokord: str) -> list[tuple[str, str, str]]:
    manifest = backup / "Manifest.db"
    if not manifest.exists():
        raise SystemExit(f"Hittar inte {manifest}. Är det en okrypterad säkerhetskopia?")
    with oppna_skrivskyddat(manifest) as db:
        return db.execute(
            "SELECT domain, relativePath, fileID FROM Files "
            "WHERE relativePath LIKE ? ORDER BY domain, relativePath",
            (f"%{sokord}%",),
        ).fetchall()


def sokvag_till_fil(backup: Path, fil_id: str) -> Path:
    """Filen ligger i en undermapp som heter som fil-ID:ts två första tecken."""
    return backup / fil_id[:2] / fil_id


def main() -> None:
    p = argparse.ArgumentParser(description="Sök filer i en iOS-säkerhetskopia")
    p.add_argument("backup", type=Path)
    p.add_argument("sokord")
    a = p.parse_args()

    traffar = sok(a.backup, a.sokord)
    if not traffar:
        print("Inga träffar.")
        return
    print(f"{'Domän':<12} {'Sökväg':<45} Fil-ID")
    for doman, sokvag, fid in traffar:
        finns = "" if sokvag_till_fil(a.backup, fid).exists() else "  (saknas)"
        print(f"{doman:<12} {sokvag:<45} {fid}{finns}")


if __name__ == "__main__":
    main()
