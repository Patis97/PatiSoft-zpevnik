# Funkce Patisova zpěvníku

Sepsáno z kódu (index.html, uvod.js, sw.js, app/src/*) a z proklikání kopie aplikace. Spouští se jako webová stránka (GitHub Pages, nebo `python -m http.server` nad složkou); data jsou v prohlížeči (IndexedDB `kapo`, localStorage `kapo-*`), volitelně písně jako `.txt` ve složce. Píseň je text s akordy nad řádky nebo v hranatých závorkách `[Am]` a s direktivami `{title:}`, `{artist:}`, `{capo:}`, `{youtube:}`…

„jen ručně“ = jde jen v opravdovém prohlížeči s člověkem (výběr složky, instalace, cizí web). Sloupec **výsledek** doplní testovací tým.

| č. | funkce | kde v aplikaci | jak ji vyvolat | co se má stát | soubor v kódu | kdo ji testuje | výsledek |
|---|---|---|---|---|---|---|---|
| 1 | Spuštění aplikace | prohlížeč / nainstalovaná aplikace | otevřít index.html (GitHub Pages) | načte se Domů bez chyb, data z prohlížeče | index.html (start, ř. ~3040) | robot, funkce | |
| 2 | Úvodní animace s raketou | celá obrazovka při otevření | první otevření okna; klik/Esc přeskočí | logo vyroste, raketa „A“ dosedne, zmizí; podruhé za okno se nehraje | uvod.js | funkce, designer | |
| 3 | Ukládání dat v prohlížeči | automaticky | jakákoli změna (píseň, nastavení, zpěvník) | uloží se do IndexedDB/localStorage, po obnovení zůstane | index.html (store/idbPut) | funkce, reviewer | |
| 4 | Načtení zálohy z GitHubu (nabídka) | okno „Nová záloha na GitHubu“ | samo při startu, je-li novější zpevnik-online.json | nabídne načtení; Teď ne / Načíst zálohu | index.html checkOnline/applyBackup | funkce, zlobil | |
| 5 | Počítání statistik | automaticky | otevření písně, spuštění aplikace | přičte otevření písně a spuštění | index.html stats | funkce | |
| 6 | Písnička dne | Domů – karta Písnička dne | samo | jedna píseň na celý den, stejná po obnovení | index.html kapo-daily | funkce | |
| 7 | Počasí | Domů – karta Počasí | samo; Změnit / Moje poloha | ukáže počasí pro město, bez internetu srozumitelná hláška | index.html wBody/wForm | funkce, zlobil | |
| 8 | Změna města počasí | Domů – Počasí – Změnit | Změnit → napsat město → Uložit | počasí pro nové město | index.html wForm | funkce | |
| 9 | Zajímavost z Wikipedie | Domů – Písnička dne – Zajímavost | klik na „Zajímavost“ | okno s články o písni/interpretovi, offline hláška | index.html wikiModal | funkce | |
| 10 | Instalace aplikace | levý panel – Nainstalovat | tlačítko se ukáže, když prohlížeč instalaci nabídne | nainstaluje aplikaci | index.html beforeinstallprompt | jen ručně (headless prohlížeč instalaci nenabízí) | |
| 11 | Offline provoz (service worker) | automaticky | otevřít bez internetu po první návštěvě | aplikace se otevře z mezipaměti | sw.js | reviewer (kód); jen ručně | |
| 12 | Dlaždice Domů (písničky, interpreti, zpěvníky, otevření) | Domů | klik na dlaždici | otevře Skladby / Zpěvníky / nejhranější | index.html .tiles data-go | funkce, pruzkum | |
| 13 | Nejhranější (seznam) | Domů | klik na píseň v seznamu | otevře píseň | index.html topList | funkce | |
| 14 | Naposledy hrané | Domů | klik na píseň | otevře píseň | index.html recent | funkce | |
| 15 | Hodiny, datum, svátek (Domů, hero) | Domů / záhlaví | samo | aktuální čas, dnešní a zítřejší svátek | index.html tick/nameDay | funkce | |
| 16 | Malý kalendář na Domů | Domů – Kalendář | klik na den / ikonu | otevře velký kalendář | index.html miniCal | funkce | |
| 17 | Velký kalendář s poznámkami | okno Kalendář | ikona kalendáře, klik na den, dvojklik | přepínání měsíců, Dnes, vybraný den, svátky | index.html calModal | funkce, pristupnost | |
| 18 | Poznámka ke dni (přidat / smazat) | okno Kalendář – pravý sloupec | napsat poznámku → Přidat; ✕ | poznámka se uloží a ukáže v kalendáři | index.html noteForm | funkce, zlobil | |
| 19 | Seznam Skladeb | záložka Skladby | klik Skladby v nabídce | všechny písně, počty | index.html renderList | robot, funkce | |
| 20 | Hledání písně | Skladby – pole Hledat | psát do pole | filtruje název i interpreta, bez háčků | index.html filter | funkce, novacek, zlobil | |
| 21 | Řazení: podle interpreta / A–Z / nejhranější | Skladby – přepínač | klik na volbu | seznam se přeřadí | index.html #sort | funkce | |
| 22 | Abecední rejstřík | Skladby – písmena A–Z | klik na písmeno | skočí na písně od písmene | index.html #alpha | funkce | |
| 23 | Filtr podle interpreta (panel Nejhranější) | Skladby – pravý panel | klik na interpreta | jen jeho písně, znovu klik zruší | index.html topArtists/afChip | funkce | |
| 24 | Nejhranější ze Skladeb / naposledy přidané | Skladby – pravý panel | klik na píseň | otevře píseň | index.html quick | funkce | |
| 25 | Nová písnička | Skladby – + Nová písnička | klik → vyplnit → Uložit | píseň přibude do Skladeb | index.html newSong/doSave | funkce, novacek, mobil | |
| 26 | Písnička z odkazu | Skladby – + Z odkazu (okno) | vložit odkaz / text → Zpracovat → Uložit | načte název, interpreta a akordy | index.html linkModal | funkce, muzikant | |
| 27 | Vložit text písně (záložka Vložit text) | okno Z odkazu – Vložit text | vložit text s akordy → Zpracovat | rozpozná akordy nad textem i [Am] | index.html lPasteGo | funkce, muzikant, zlobil | |
| 28 | Tlačítko do prohlížeče (+ Do zpěvníku) | okno Z odkazu – Tlačítko do prohlížeče | přetáhnout do záložek, kliknout na stránce s písní | otevře zpěvník s písní k uložení | index.html bmLink | jen ručně (vyžaduje cizí web) | |
| 29 | Import TXT / PDF | Skladby – Importovat (TXT, PDF) | vybrat soubor | písně se přidají | index.html #imp | funkce, muzikant | |
| 30 | Úložiště / zdroj písní (složka) | Skladby – Úložiště (okno) | připojit složku, přejmenovat, exportovat, smazat | písně ve složce .txt | index.html cfgModal | jen ručně (výběr složky nejde v neviditelném prohlížeči); reviewer | |
| 31 | Koš (obnovení smazaných) | Skladby – Úložiště/Koš | otevřít koš → obnovit | smazaná píseň se vrátí | index.html trashModal | funkce, zlobil | |
| 32 | Seznam zpěvníků | záložka Zpěvníky | klik Zpěvníky | karty zpěvníků, prázdný stav | index.html booksHome | funkce, novacek | |
| 33 | Nový zpěvník | Zpěvníky – + Nový zpěvník | název → Vytvořit | zpěvník přibude | index.html addBook/nbLocal | funkce, novacek | |
| 34 | Otevřít zpěvník / zpět na seznam | Zpěvníky – karta | klik na kartu; ← Zpět | písně zpěvníku | index.html bookCards/backBooks | funkce | |
| 35 | Přidat do zpěvníku ze Skladeb | Zpěvník – + Přidat ze Skladeb (okno) | vybrat písně → Přidat vybrané | písně ve zpěvníku | index.html pickModal | funkce | |
| 36 | Do zpěvníku… (z písně) | píseň – Do zpěvníku… | vybrat zpěvník / vytvořit nový | píseň se přidá do zpěvníku | index.html copyModal | funkce, novacek | |
| 37 | Odebrat ze zpěvníku | píseň ve zpěvníku – Odebrat ze zpěvníku | klik | píseň zmizí ze zpěvníku, ve Skladbách zůstane | index.html rmList | funkce | |
| 38 | Smazat zpěvník / přejmenovat | Zpěvník – nastavení karty | klik | zpěvník zmizí, písně zůstanou | index.html cfRemove/cfName | funkce, zlobil | |
| 39 | Export zpěvníku / písně (Word, PDF, TXT, záloha) | Zpěvník – Export; píseň – Export (okno) | formát → Exportovat | stáhne se soubor ve zvoleném formátu | index.html expModal/expGo | funkce | |
| 40 | Zobrazení písně s akordy | píseň | klik na píseň v seznamu | text, akordy nad slabikami, diagramy | index.html render/#out | funkce, muzikant | |
| 41 | Rozpoznání akordů | píseň / editor | text s akordy | akordy obarvené, slova nezaměněná za akordy | index.html parse/tokChord/splitGlued | muzikant, reviewer, funkce | |
| 42 | Transpozice | píseň – Transpozice −/+ , šipky ↑↓ | klik / klávesa | akordy o půltón, basový tón také, zpět = původní | index.html tDn/tUp/fmt | funkce, muzikant | |
| 43 | Kapodastr | píseň – Kapodastr −/+ | klik | hmaty se přepočítají, zní stejně | index.html cDn/cUp | funkce, muzikant | |
| 44 | Vynulovat posun a kapodastr | píseň – Vynulovat | klik | transpozice i kapodastr 0 | index.html #reset | funkce | |
| 45 | Tónina (původně / zní / hraješ) | píseň – Kapodastr a tónina | samo | správné tóniny podle akordů | index.html keyOf | muzikant | |
| 46 | Česká / anglická notace (H,B / B,Bb) | píseň – přepínač notace | klik | H↔B, B↔Bb všude stejně | index.html #nota | muzikant, funkce | |
| 47 | Posuvky auto / ♯ / ♭ | píseň – přepínač | klik | akordy s křížky nebo béčky | index.html #acc | muzikant | |
| 48 | Velikost písma A−/A+ | píseň | klik | písmo menší/větší, akordy drží nad slabikou | index.html fsDn/fsUp | funkce, muzikant, mobil | |
| 49 | Jen text (skrýt akordy) | píseň – Jen text | klik | akordy zmizí / vrátí se | index.html #hide | funkce | |
| 50 | Automatický posun | píseň – ▶ Auto posun, rychlost, Začít za | klik, posuvník, výběr zpoždění | text se plynule posouvá, zpoždění s odpočtem | index.html play/speed/delay | funkce, muzikant | |
| 51 | Vlastní zpoždění posunu | píseň – Začít za – Vlastní… | výběr Vlastní… → okno | nastaví vlastní počet sekund | index.html delayModal | funkce | |
| 52 | Další / předchozí písnička | píseň – šipky, klávesy ← → mezerník | klik / klávesa | otevře sousední píseň | index.html goSong/navState | funkce, pristupnost | |
| 53 | Zpět na seznam (na místo, kde jsem skončil) | píseň – ← Zpět na seznam | klik | seznam na stejném místě, píseň zvýrazněná | index.html back/backToSpot | funkce | |
| 54 | Klik na interpreta | píseň – jméno interpreta | klik | Skladby filtrované podle interpreta | index.html showArtist | funkce | |
| 55 | Diagramy akordů v písni | píseň – Akordy v písni | samo | diagramy hmatů použitých akordů | index.html songDg | muzikant | |
| 56 | Metronom u písně | píseň – Metronom (smDn/smUp/smPlay/smTap/smMute) | klik | tempo písně, ťukání, ztlumení | index.html sm* | funkce | |
| 57 | YouTube přehrávač a hlasitost | píseň s {youtube:} | samo / posuvník hlasitosti | přehrávač vpravo, hlasitost se uloží | index.html ytv/ytVol | funkce (zástupný YouTube) | |
| 58 | Tisk písně | píseň – Tisk | klik | tisková verze (bez ovládání) | index.html #print | funkce (tiskové CSS), muzikant | |
| 59 | Upravit píseň | píseň – Upravit | klik → změnit → Uložit | změny se uloží | index.html editBtn/doSave | funkce, novacek | |
| 60 | Editor: Akordy klikáním | editor – Akordy klikáním | vybrat akord, kliknout na písmeno | akord se vloží nad slabiku | index.html cEdit/palette | funkce, muzikant | |
| 61 | Editor: Text | editor – Text | psát do pole | text s akordy | index.html eBody | funkce | |
| 62 | Převést [akordy] nad řádky | editor – tlačítko | klik | [Am] uvnitř textu → akordy nad řádky | index.html eInline | muzikant, funkce | |
| 63 | Neuložené změny (Uložit / Zahodit) | editor → odchod jinam | změnit a odejít | okno Neuložené změny | index.html unsavedModal | funkce, zlobil, mobil | |
| 64 | Smazat píseň (dva kliky, do koše) | píseň – Smazat / editor – Smazat písničku | klik, „Opravdu smazat? Klikni znovu“ | píseň do koše | index.html deleteSong | funkce, zlobil | |
| 65 | Odkaz YouTube v editoru | editor – Odkaz na YouTube | vložit odkaz → Uložit | přehrávač u písně | index.html eYt | funkce | |
| 66 | Nastavení písně se pamatuje | píseň | transpozice, kapodastr, tempo, sloupce | po znovuotevření stejné | index.html kapo-songs | funkce | |
| 67 | Režim soustředění | píseň – Režim soustředění / klávesa F | klik | celá obrazovka jen s písní, hodiny | index.html openFocus | robot, funkce, muzikant | |
| 68 | Soustředění: posun, rychlost, zpoždění | soustředění – ▶ Posun, −/+ | klik | plynulý posun | index.html fPlay/fSpeed/fDelay | funkce | |
| 69 | Soustředění: sloupce, písmo, jen text, metronom | soustředění – Sloupce, A−/A+, Jen text, ♩ | klik | rozvržení se změní | index.html fCols/fFs/fHide/fMet | funkce | |
| 70 | Soustředění: další / předchozí píseň, zavřít | soustředění – šipky, Zavřít ✕, Esc | klik / klávesa | sousední píseň / zavře | index.html fPrevS/fNextS/fClose | funkce, pristupnost | |
| 71 | Akordy – Hmaty (hledání, tón, druh) | záložka Akordy – Hmaty | hledat akord, klik na tón a druh | diagram hmatu, zvuk | index.html chFind/pRoot/pQual | funkce, muzikant | |
| 72 | Akordy – Přechody | Akordy – Přechody | klik | tabulka přechodů s ozdobami, přehrání | index.html OZ | muzikant | |
| 73 | Akordy – Ozdoby akordů | Akordy – Ozdoby | klik, přehrát | taby ozdob, zvuk | index.html OZ_ORN | muzikant | |
| 74 | Ladička | záložka Ladička | Zapnout ladičku, A4 −/+ | poslouchá mikrofon, ukazuje tón a odchylku | index.html micBtn/a4 | funkce (bez mikrofonu), muzikant | |
| 75 | Metronom (záložka) | záložka Metronom | Spustit, −/+, posuvník, Ťukni, takty | tiká, tempo, takt; mezerník spustí/zastaví | index.html metBtn/bpm/tap/meter | funkce | |
| 76 | Vzhled (motivy) | levý panel – Vzhled (okno) | výběr motivu | barvy aplikace se změní | index.html skinModal | funkce, designer | |
| 77 | Světlý / tmavý / podle systému | okno Vzhled – přepínač | klik | světlý nebo tmavý vzhled | index.html #theme | funkce, designer | |
| 78 | Skrýt levý panel | záhlaví – tlačítko vlevo | klik | panel se schová / ukáže | index.html sideTgl | funkce | |
| 79 | Data a záloha (okno) | levý panel – Data a záloha | klik | přehled, kde jsou data | index.html dataModal | funkce | |
| 80 | Stáhnout zálohu (JSON) | okno Data a záloha | klik | stáhne se záloha | index.html bkup | funkce | |
| 81 | Obnovit ze zálohy | okno Data a záloha – Obnovit | vybrat soubor JSON | data se nahradí zálohou | index.html restore | funkce, zlobil | |
| 82 | Záloha pro GitHub / zkontrolovat | okno Data a záloha | klik | stáhne zpevnik-online.json / zkontroluje | index.html bkupGh/ghCheck | funkce | |
| 83 | Co je nového (verze) | levý panel – Verze | klik | okno s historií změn | index.html verModal | funkce | |
| 84 | Nápověda (Jak to funguje) | editor – ikona ? | klik | okno s nápovědou | index.html helpModal | funkce | |
| 85 | Klávesové zkratky | píseň / metronom | ← → mezerník ↑ ↓ + − F Esc | další píseň, transpozice, rychlost, soustředění | index.html keydown (ř. ~3016) | funkce, pristupnost | |
| 86 | Telefon: spodní lišta a úpravy pro mobil | šířka do 760 px | otevřít na telefonu | spodní lišta, nic se neschová za lištu | index.html @media 760 | mobil, kontrola | |
| 87 | Nový vzhled: záložky s pilulkou | novy/ – záhlaví | klik na záložku | pilulka se natáhne, obsah se přepne | app/src/App.jsx Tabs | robot, funkce, designer | |
| 88 | Nový vzhled: hodiny a kalendář v záhlaví | novy/ – záhlaví vpravo | klik; znovu = zavřít (jiný zvuk) | otevře/zavře kalendář | app/src/App.jsx | robot, funkce | |
| 89 | Nový vzhled: levý panel s akcemi | novy/ – levý panel | Hledat, Nová písnička, Z odkazu, Data, vzhled | provede akci ve stránce | app/src/App.jsx Rail | funkce, pristupnost | |
| 90 | Nový vzhled: schovat / ukázat panel | novy/ – záliv s šipkou | klik | panel se schová, obsah se roztáhne | app/src/App.jsx | robot, funkce | |
| 91 | Nový vzhled: Nastavení | novy/ – ozubené kolo | klik; volby | vzhled, barva, vzhled stránek, kytary, úvod, zvuky | app/src/Settings.jsx | funkce, designer | |
| 92 | Nový vzhled: barevné motivy a vzhled stránek | novy/ Nastavení | klik na barvu / motiv | barvy rozhraní i stránek | app/src/Settings.jsx, index.html embed | funkce, designer | |
| 93 | Nový vzhled: zvuky rozhraní | novy/ Nastavení – Zvuky | zapnout, hlasitost, vyzkoušet | jemné zvuky | app/src/uisound.js | funkce (jen že nepadá) | |
| 94 | Nový vzhled: spodní lišta a Více (mobil) | novy/ na telefonu | klik na Více | nabídka všech záložek a akcí | app/src/App.jsx | mobil | |
| 95 | Nový vzhled: klik vedle okna ho zavře | novy/ – okno otevřené | klik do záhlaví/panelu | okno se zavře | app/src/App.jsx, index.html zpCloseModals | funkce | |
| 96 | Nový vzhled: režim soustředění skryje rozhraní | novy/ – píseň – soustředění | klik | záhlaví a panel zmizí | app/src/App.jsx zpFocus | funkce | |
