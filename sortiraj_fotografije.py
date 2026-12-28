#!/usr/bin/env python3
"""
Skripta za sortiranje fotografija/videa po datumu kreiranja i pronalaženje duplikata.

ŠTA RADI:
- Prolazi kroz SOURCE_FOLDER i sve njegove podfoldere
- Za svaki fajl (sliku/video) pokušava da nađe pravi datum snimanja (EXIF/metadata),
  a ako ga nema, koristi datum fajla na disku
- Prepoznaje duplikate poredeći SADRŽAJ fajla (hash), ne samo ime
- Kopira sve JEDINSTVENE fajlove u OUTPUT_FOLDER, raspoređene po godinama i mesecima
  (npr. 2026/05 May/03 May 2026 14-30-00.jpg)
- Duplikate NE BRIŠE automatski iz originala - pravi log fajl da ih prvo pregledaš

ZAHTEVA:
- Python 3 (već je na Mac-u)
- exiftool -> instaliraj sa: brew install exiftool
  (ako nemaš Homebrew: https://brew.sh)
"""

import subprocess
import json
import hashlib
import shutil
import os
import sys
import re
from pathlib import Path
from datetime import datetime

# ===================== PODESI OVO PRE POKRETANJA =====================
SOURCE_FOLDER = "/Users/tamara/Desktop/Uspomene"       # folder sa svim slikama/videima (i podfolderima)
OUTPUT_FOLDER = "/Users/tamara/Desktop/sortSlike"    # gde ide sortiran, deduplikovan rezultat
DELETE_DUPLICATES_FROM_SOURCE = False   # promeni u True TEK NAKON što pregledaš duplikati_log.txt
# ========================================================================

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".heic", ".heif", ".gif", ".tif", ".tiff", ".bmp", ".webp", ".dng"}
VIDEO_EXTS = {".mov", ".mp4", ".m4v", ".avi", ".mkv", ".3gp"}
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def get_all_files(folder, output):
    output = Path(output).resolve()
    return [p for p in Path(folder).rglob("*")
            if p.is_file()
            and p.suffix.lower() in IMAGE_EXTS | VIDEO_EXTS
            and not p.name.startswith("._")             # skriveni macOS fajlovi
            and output not in p.resolve().parents]      # ne obrađuj izlazni folder


def date_from_name(name):
    """Datum iz imena, npr. IMG-20240315-WA0001 ili Screenshot 2024-03-15."""
    m = re.search(r"(?<!\d)(20\d{2})[-_]?(\d{2})[-_]?(\d{2})(?:[-_ ](\d{2})(\d{2})(\d{2}))?(?!\d)", name)
    if not m:
        return None
    try:
        return datetime(*(int(x) for x in m.groups() if x is not None))
    except ValueError:
        return None


def get_date(filepath):
    """Redosled: metapodaci (exiftool), datum iz imena fajla, datum fajla na disku."""
    try:
        result = subprocess.run(
            ["exiftool", "-j", "-api", "QuickTimeUTC", "-DateTimeOriginal",
             "-CreationDate", "-CreateDate", "-MediaCreateDate", str(filepath)],
            capture_output=True, text=True, check=True
        )
        data = json.loads(result.stdout)[0]
        # CreationDate mora pre CreateDate: kod iPhone videa čuva lokalno vreme
        for key in ("DateTimeOriginal", "CreationDate", "CreateDate", "MediaCreateDate"):
            try:
                return datetime.strptime(str(data.get(key, ""))[:19], "%Y:%m:%d %H:%M:%S")
            except ValueError:
                continue
    except Exception as e:
        print(f"  UPOZORENJE: ne mogu da pročitam metapodatke: {filepath.name} ({e})")
    return date_from_name(filepath.name) or datetime.fromtimestamp(filepath.stat().st_mtime)


def file_hash(filepath, chunk_size=8192):
    """Računa SHA256 hash sadržaja fajla da bi se prepoznali pravi duplikati."""
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(chunk_size), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    # folder može da se zada i u komandi: python3 sortiraj_fotografije.py ~/Desktop/mag
    source = Path(sys.argv[1] if len(sys.argv) > 1 else SOURCE_FOLDER).expanduser()
    output = Path(OUTPUT_FOLDER)

    if not source.exists():
        print(f"GREŠKA: folder ne postoji: {source}")
        print("Proveri putanju u SOURCE_FOLDER na vrhu skripte.")
        return

    if shutil.which("exiftool") is None:
        print("GREŠKA: exiftool nije instaliran. Pokreni: brew install exiftool")
        return

    if output.resolve() == source.resolve():
        print("GREŠKA: izlazni folder mora biti različit od izvornog.")
        return

    output.mkdir(parents=True, exist_ok=True)

    files = get_all_files(source, output)
    print(f"Pronađeno {len(files)} fajlova (slika/videa).\n")

    print("Računam datume i hash-eve (ovo može potrajati za veliki broj fajlova)...")
    file_info = []
    for i, f in enumerate(files, 1):
        date = get_date(f)
        h = file_hash(f)
        file_info.append({"path": f, "date": date, "hash": h})
        if i % 50 == 0:
            print(f"  ...obrađeno {i}/{len(files)}")

    # Grupisanje po hash-u - prepoznavanje duplikata (zadržava se najstariji primerak)
    seen_hashes = {}
    duplicates = []
    unique_files = []
    for info in sorted(file_info, key=lambda x: x["date"]):
        if info["hash"] in seen_hashes:
            duplicates.append(info)
        else:
            seen_hashes[info["hash"]] = info
            unique_files.append(info)

    print(f"\nJedinstvenih fajlova: {len(unique_files)}")
    print(f"Duplikata pronađeno: {len(duplicates)}")

    # Kopiranje jedinstvenih fajlova, sortiranih hronološki, sa datumom u imenu
    unique_files.sort(key=lambda x: x["date"])
    for info in unique_files:
        d = info["date"]
        month = MONTHS[d.month - 1]
        folder = output / str(d.year) / f"{d.month:02d} {month}"
        folder.mkdir(parents=True, exist_ok=True)

        name = f"{d.day:02d} {month} {d.year}"
        if (d.hour, d.minute, d.second) != (0, 0, 0):   # 00-00-00 = vreme nepoznato
            name += f" {d:%H-%M-%S}"
        ext = info["path"].suffix.lower()

        dest = folder / f"{name}{ext}"
        counter = 2
        # isto ime, a drugi sadržaj: dodaj broj; isti sadržaj: već je kopiran
        while dest.exists() and file_hash(dest) != info["hash"]:
            dest = folder / f"{name} ({counter}){ext}"
            counter += 1
        if not dest.exists():
            shutil.copy2(info["path"], dest)
        os.utime(dest, (d.timestamp(), d.timestamp()))

    print(f"\nGotovo. Sortirani, deduplikovani fajlovi su u:\n  {output}")

    # Log fajl sa listom duplikata za pregled
    log_path = output.parent / "duplikati_log.txt"
    with open(log_path, "w") as log:
        log.write(f"Pronađeno {len(duplicates)} duplikata (identičan sadržaj fajla kao neki drugi fajl):\n\n")
        for d in duplicates:
            original = seen_hashes[d["hash"]]["path"]
            log.write(f"DUPLIKAT: {d['path']}\n  (isti sadržaj kao: {original})\n\n")
    print(f"Lista duplikata sačuvana u:\n  {log_path}")

    if DELETE_DUPLICATES_FROM_SOURCE:
        print("\nBrišem duplikate iz originalnog foldera...")
        for d in duplicates:
            d["path"].unlink()
        print(f"Obrisano {len(duplicates)} duplikata iz originala.")
    else:
        print("\nDuplikati NISU obrisani iz originalnog foldera (DELETE_DUPLICATES_FROM_SOURCE = False).")
        print("Prvo pregledaj izlazni folder i duplikati_log.txt.")
        print("Ako je sve u redu, promeni DELETE_DUPLICATES_FROM_SOURCE na True i pokreni skriptu ponovo.")


if __name__ == "__main__":
    main()
