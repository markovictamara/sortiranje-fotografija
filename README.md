# Sortiranje fotografija: cheat sheet

Kopira slike i videe iz foldera (i svih podfoldera) u `~/Desktop/sortSlike`, po datumu snimanja i bez duplikata. **Originali se ne menjaju.**

```
sortSlike/
  2026/
    05 May/
      03 May 2026 14-30-00.jpg
      03 May 2026 14-30-00 (2).jpg   <- dve slike u istoj sekundi
    08 Aug/
```

## Instalacija (jednom)

```bash
brew install exiftool
git clone https://github.com/markovictamara/sortiranje-fotografija.git ~/Desktop/sortiranje-novo
```

## Pokretanje

```bash
cd ~/Desktop/sortiranje-novo
python3 sortiraj_fotografije.py ~/Desktop/mag
open ~/Desktop/sortSlike
```

Umesto `~/Desktop/mag` može bilo koji folder. U Finder-u sortiraj po **Name**.

## Provera

| Šta | Komanda |
|---|---|
| Broj sortiranih fajlova | `find ~/Desktop/sortSlike -type f ! -name .DS_Store \| wc -l` |
| Spisak duplikata | `cat ~/Desktop/duplikati_log.txt` |
| Datumi jednog fajla | `exiftool -time:all -a -G1 FAJL` |
| Veličina foldera | `du -sh ~/Desktop/mag` |

## Ponovo od nule

```bash
mv ~/Desktop/sortSlike ~/.Trash/sortSlike_$(date +%s)
```

## Slanje izmena na GitHub

```bash
git add sortiraj_fotografije.py README.md
git commit -m "Opis izmene"
git push
```

## Dobro je znati

- Datum se čita iz metapodataka, pa iz imena fajla, pa iz datuma fajla na disku (ovo poslednje može biti netačno).
- Ako je vreme nepoznato, u imenu je samo datum.
- Izlazni folder se menja u `OUTPUT_FOLDER` na vrhu skripte.
- `DELETE_DUPLICATES_FROM_SOURCE = True` **trajno** briše duplikate iz originala. Prvo pregledaj log i napravi rezervnu kopiju.
