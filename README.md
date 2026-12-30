# Sortiranje fotografija: cheat sheet

Kopira slike i videe iz izabranog foldera (i svih njegovih podfoldera) u `~/Desktop/sortSlike`, po datumu snimanja i bez duplikata. **Originali se ne menjaju.**

U komandama zameni `IME_FOLDERA` imenom svog foldera sa slikama na Desktop-u. Navodnike ostavi, da radi i kad ime ima razmake.

## Instalacija (jednom)

Ako nemaš Homebrew: https://brew.sh

```bash
brew install exiftool
git clone https://github.com/markovictamara/sortiranje-fotografija.git ~/Desktop/sortiranje-fotografija
```

Ako umesto toga skineš ZIP, folder se zove `sortiranje-fotografija-main`, pa to ime koristi u `cd` komandi.

## Pokretanje

```bash
cd ~/Desktop/sortiranje-fotografija
python3 sortiraj_fotografije.py ~/Desktop/"IME_FOLDERA"
open ~/Desktop/sortSlike
```

Folder `sortSlike` skripta sama napravi. U Finder-u sortiraj po **Name**.

## Rezultat

```
sortSlike/
  GODINA/
    05 May/
      03 May GODINA 14-30-00.jpg
      03 May GODINA 14-30-00 (2).jpg   <- dve slike u istoj sekundi
    08 Aug/
```

## Provera

| Šta | Komanda |
|---|---|
| Broj sortiranih fajlova | `find ~/Desktop/sortSlike -type f ! -name .DS_Store \| wc -l` |
| Spisak duplikata | `cat ~/Desktop/duplikati_log.txt` |
| Datumi jednog fajla | `exiftool -time:all -a -G1 FAJL` |
| Veličina foldera | `du -sh ~/Desktop/"IME_FOLDERA"` |

## Ponovo od nule

```bash
mv ~/Desktop/sortSlike ~/.Trash/sortSlike_$(date +%s)
```

## Dobro je znati

- Datum se čita iz metapodataka, pa iz imena fajla, pa iz datuma fajla na disku (ovo poslednje može biti netačno).
- Ako je vreme nepoznato, u imenu je samo datum.
- Folder `sortSlike` sadrži kopije, pa na disku treba da ima mesta.
- `DELETE_DUPLICATES_FROM_SOURCE = True` **trajno** briše duplikate iz originala. Prvo pregledaj log i napravi rezervnu kopiju.
