"""Skapar en PÅHITTAD iOS-säkerhetskopia att testa skripten mot.

Strukturen efterliknar en riktig okrypterad säkerhetskopia:
  backup/Manifest.db          kopplar fil-ID till domän och sökväg
  backup/3d/3d0d7e5f...       meddelandedatabasen (sms.db)

Alla namn, nummer och meddelanden är påhittade.
"""
import hashlib
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

BACKUP = Path(__file__).parent / "backup"
APPLE_EPOK = datetime(2001, 1, 1, tzinfo=timezone.utc)


def fil_id(doman: str, sokvag: str) -> str:
    """iOS namnger varje fil med SHA-1 av 'domän-sökväg'."""
    return hashlib.sha1(f"{doman}-{sokvag}".encode(), usedforsecurity=False).hexdigest()


def apple_tid_ns(ar, man, dag, tim, minut) -> int:
    """Tid som nanosekunder sedan 2001-01-01 (format i nyare iOS)."""
    t = datetime(ar, man, dag, tim, minut, tzinfo=timezone.utc)
    return int((t - APPLE_EPOK).total_seconds()) * 1_000_000_000


def skapa_sms_db(sokvag: Path) -> None:
    db = sqlite3.connect(sokvag)
    db.executescript("""
        CREATE TABLE handle (ROWID INTEGER PRIMARY KEY, id TEXT, service TEXT);
        CREATE TABLE message (ROWID INTEGER PRIMARY KEY, text TEXT, date INTEGER,
                              is_from_me INTEGER, handle_id INTEGER, service TEXT);
    """)
    db.executemany("INSERT INTO handle VALUES (?, ?, ?)", [
        (1, "DEMO-KONTAKT-01", "iMessage"),
        (2, "DEMO-KONTAKT-02", "SMS"),
    ])
    db.executemany("INSERT INTO message VALUES (?, ?, ?, ?, ?, ?)", [
        (1, "Hej! Ses vi kl 18?", apple_tid_ns(2026, 12, 1, 16, 2), 0, 1, "iMessage"),
        (2, "Ja, vid stationen.", apple_tid_ns(2026, 12, 1, 16, 5), 1, 1, "iMessage"),
        (3, "Din kod är 123456", apple_tid_ns(2026, 12, 2, 9, 14), 0, 2, "SMS"),
        (4, "Glöm inte boken", apple_tid_ns(2026, 12, 3, 12, 30), 0, 1, "iMessage"),
        (5, "Tack, tar med den!", apple_tid_ns(2026, 12, 3, 12, 41), 1, 1, "iMessage"),
        (6, "Paketet är levererat", apple_tid_ns(2026, 12, 4, 8, 0), 0, 2, "SMS"),
    ])
    db.commit()
    db.close()


def main() -> None:
    BACKUP.mkdir(parents=True, exist_ok=True)
    doman, sokvag = "HomeDomain", "Library/SMS/sms.db"
    fid = fil_id(doman, sokvag)

    mapp = BACKUP / fid[:2]
    mapp.mkdir(exist_ok=True)
    sms_fil = mapp / fid
    sms_fil.unlink(missing_ok=True)
    skapa_sms_db(sms_fil)

    manifest = BACKUP / "Manifest.db"
    manifest.unlink(missing_ok=True)
    db = sqlite3.connect(manifest)
    db.execute("CREATE TABLE Files (fileID TEXT PRIMARY KEY, domain TEXT, "
               "relativePath TEXT, flags INTEGER, file BLOB)")
    db.execute("INSERT INTO Files VALUES (?, ?, ?, 1, NULL)", (fid, doman, sokvag))
    db.commit()
    db.close()
    print(f"Demosäkerhetskopia skapad i {BACKUP}")


if __name__ == "__main__":
    main()
