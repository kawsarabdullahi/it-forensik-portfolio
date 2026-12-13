"""Exporterar meddelanden från sms.db i en iOS-säkerhetskopia till en CSV-tidslinje.

Forensiska principer:
  * databasen öppnas skrivskyddat (mode=ro)
  * SHA-256 räknas ut före och efter analysen för att visa att filen inte ändrats

Användning:
  python3 analysera_sms.py <mapp-med-säkerhetskopia> -o meddelanden.csv
"""
import argparse
import csv
import hashlib
import sqlite3
from pathlib import Path

SMS_FIL_ID = "3d0d7e5fb2ce288813306e4d4636395e047a3d28"  # SHA-1 av HomeDomain-Library/SMS/sms.db

# Apple räknar tid från 2001-01-01. Nyare iOS sparar nanosekunder, äldre sekunder.
FRAGA = """
SELECT
    m.ROWID AS id,
    datetime(
        CASE WHEN m.date > 1000000000000 THEN m.date / 1000000000 ELSE m.date END
        + 978307200, 'unixepoch', 'localtime') AS tid,
    CASE m.is_from_me WHEN 1 THEN 'Skickat' ELSE 'Mottaget' END AS riktning,
    h.id AS kontakt,
    m.service AS tjanst,
    m.text AS text
FROM message AS m
LEFT JOIN handle AS h ON h.ROWID = m.handle_id
ORDER BY m.date;
"""


def sha256(fil: Path) -> str:
    h = hashlib.sha256()
    with fil.open("rb") as f:
        for block in iter(lambda: f.read(65536), b""):
            h.update(block)
    return h.hexdigest()


def main() -> None:
    p = argparse.ArgumentParser(description="Exportera meddelanden till CSV")
    p.add_argument("backup", type=Path)
    p.add_argument("-o", "--ut", type=Path, default=Path("meddelanden.csv"))
    a = p.parse_args()

    sms_db = a.backup / SMS_FIL_ID[:2] / SMS_FIL_ID
    if not sms_db.exists():
        raise SystemExit(f"Hittar inte meddelandedatabasen: {sms_db}")

    hash_fore = sha256(sms_db)
    print(f"SHA-256 före analys:  {hash_fore}")

    with sqlite3.connect(f"file:{sms_db}?mode=ro", uri=True) as db:
        markor = db.execute(FRAGA)
        kolumner = [k[0] for k in markor.description]
        rader = markor.fetchall()

    with a.ut.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(kolumner)
        w.writerows(rader)

    hash_efter = sha256(sms_db)
    print(f"SHA-256 efter analys: {hash_efter}")
    print("Integritet:", "OK, filen är oförändrad" if hash_fore == hash_efter else "VARNING, filen har ändrats!")
    print(f"{len(rader)} meddelanden exporterade till {a.ut}")


if __name__ == "__main__":
    main()
