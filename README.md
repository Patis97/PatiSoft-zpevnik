# Patisův zpěvník

Osobní zpěvník s akordy pro kytaru a ukulele. Celá aplikace je jeden soubor `index.html`, nepotřebuje server ani instalaci.

**Spustit:** https://patis97.github.io/PatiSoft-zpevnik/ (po zapnutí GitHub Pages), nebo otevřít `index.html` v Chrome / Edge.

## Co umí
- **Domů** – hodiny, datum, svátek, počasí, statistiky (nejhranější písničky a interpreti, naposledy hrané, písnička dne).
- **Zpěvníky** – víc zpěvníků, každý s vlastním názvem, barvou a nástrojem. Písničky jsou ve složce v počítači jako `.txt` (ChordPro hlavička), nebo jen v prohlížeči.
- **Písnička** – transpozice, kapodastr s návrhem nejsnazšího pražce, auto posun, režim soustředění (celá písnička na jedné obrazovce ve sloupcích), diagramy akordů, tisk.
- **Import** – TXT/ChordPro a PDF z YouSongs.cz, včetně celých zpěvníků (rozdělí se na písničky).
- **Akordy**, **Ladička** (mikrofon), **Metronom**.
- Záloha a obnova všech dat do JSON.

## Kde jsou data
| Co | Kde |
|---|---|
| Písničky (zpěvník se složkou) | `.txt` soubory ve vybrané složce v počítači |
| Statistiky, nastavení písniček | v prohlížeči + `zpevnik-data.json` ve složce |
| Zpěvník „jen v prohlížeči“ | v prohlížeči (IndexedDB) |

Písničky ani osobní data se do tohoto repozitáře nenahrávají (viz `.gitignore`).

## Formát písničky
```
{title: Název}
{artist: Interpret}
{capo: 2}
{transpose: 0}
C           G
Text písničky s akordy nad řádkem
```
Akordy mohou být i v textu v hranatých závorkách: `[Am]text [F]dál`.

## Nový vzhled (zkušební)

Nové rozhraní ve stylu PatiSoft (React 19, Vite, Tailwind 4, Motion) je ve složce `app/` a sestavuje se do jednoho souboru `novy/index.html`:

```
cd app
npm install
npm run build
```

Otevře se na adrese https://patis97.github.io/PatiSoft-zpevnik/novy/. Stránky zpěvníku zatím běží z původní verze uvnitř nového rozhraní (stejná data a chování) a postupně se budou převádět.
