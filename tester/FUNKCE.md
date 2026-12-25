# Funkce Patisova zpěvníku

Sepsáno z kódu (index.html, uvod.js, sw.js, app/src/*) a z proklikání kopie aplikace. Spouští se jako webová stránka (GitHub Pages, nebo `python -m http.server` nad složkou); data jsou v prohlížeči (IndexedDB `kapo`, localStorage `kapo-*`), volitelně písně jako `.txt` ve složce. Píseň je text s akordy nad řádky nebo v hranatých závorkách `[Am]` a s direktivami `{title:}`, `{artist:}`, `{capo:}`, `{youtube:}`…

„jen ručně“ = jde jen v opravdovém prohlížeči s člověkem (výběr složky, instalace, cizí web). Sloupec **výsledek** doplní testovací tým.

| č. | funkce | kde v aplikaci | jak ji vyvolat | co se má stát | soubor v kódu | kdo ji testuje | výsledek |
|---|---|---|---|---|---|---|---|
| 1 | Spuštění aplikace | prohlížeč / nainstalovaná aplikace | otevřít index.html (GitHub Pages) | načte se Domů bez chyb, data z prohlížeče | index.html (start, ř. ~3040) | robot, funkce | funguje |
| 2 | Úvodní animace s raketou | celá obrazovka při otevření | první otevření okna; klik/Esc přeskočí | logo vyroste, raketa „A“ dosedne, zmizí; podruhé za okno se nehraje | uvod.js | funkce, designer | funguje |
| 3 | Ukládání dat v prohlížeči | automaticky | jakákoli změna (píseň, nastavení, zpěvník) | uloží se do IndexedDB/localStorage, po obnovení zůstane | index.html (store/idbPut) | funkce, reviewer | chyba (oprava 7) |
| 4 | Načtení zálohy z GitHubu (nabídka) | okno „Nová záloha na GitHubu“ | samo při startu, je-li novější zpevnik-online.json | nabídne načtení; Teď ne / Načíst zálohu | index.html checkOnline/applyBackup | funkce, zlobil | chyba (oprava 3) |
| 5 | Počítání statistik | automaticky | otevření písně, spuštění aplikace | přičte otevření písně a spuštění | index.html stats | funkce | funguje |
| 6 | Písnička dne | Domů – karta Písnička dne | samo | jedna píseň na celý den, stejná po obnovení | index.html kapo-daily | funkce | funguje |
| 7 | Počasí | Domů – karta Počasí | samo; Změnit / Moje poloha | ukáže počasí pro město, bez internetu srozumitelná hláška | index.html wBody/wForm | funkce, zlobil | funguje |
| 8 | Změna města počasí | Domů – Počasí – Změnit | Změnit → napsat město → Uložit | počasí pro nové město | index.html wForm | funkce | funguje |
| 9 | Zajímavost z Wikipedie | Domů – Písnička dne – Zajímavost | klik na „Zajímavost“ | okno s články o písni/interpretovi, offline hláška | index.html wikiModal | funkce | funguje |
| 10 | Instalace aplikace | levý panel – Nainstalovat | tlačítko se ukáže, když prohlížeč instalaci nabídne | nainstaluje aplikaci | index.html beforeinstallprompt | jen ručně (headless prohlížeč instalaci nenabízí) | neověřeno – instalace jen ručně |
| 11 | Offline provoz (service worker) | automaticky | otevřít bez internetu po první návštěvě | aplikace se otevře z mezipaměti | sw.js | reviewer (kód); jen ručně | neověřeno – offline jen ručně, service worker v testu blokován |
| 12 | Dlaždice Domů (písničky, interpreti, zpěvníky, otevření) | Domů | klik na dlaždici | otevře Skladby / Zpěvníky / nejhranější | index.html .tiles data-go | funkce, pruzkum | funguje |
| 13 | Nejhranější (seznam) | Domů | klik na píseň v seznamu | otevře píseň | index.html topList | funkce | funguje |
| 14 | Naposledy hrané | Domů | klik na píseň | otevře píseň | index.html recent | funkce | funguje |
| 15 | Hodiny, datum, svátek (Domů, hero) | Domů / záhlaví | samo | aktuální čas, dnešní a zítřejší svátek | index.html tick/nameDay | funkce | funguje |
| 16 | Malý kalendář na Domů | Domů – Kalendář | klik na den / ikonu | otevře velký kalendář | index.html miniCal | funkce | funguje |
| 17 | Velký kalendář s poznámkami | okno Kalendář | ikona kalendáře, klik na den, dvojklik | přepínání měsíců, Dnes, vybraný den, svátky | index.html calModal | funkce, pristupnost | funguje |
| 18 | Poznámka ke dni (přidat / smazat) | okno Kalendář – pravý sloupec | napsat poznámku → Přidat; ✕ | poznámka se uloží a ukáže v kalendáři | index.html noteForm | funkce, zlobil | funguje |
| 19 | Seznam Skladeb | záložka Skladby | klik Skladby v nabídce | všechny písně, počty | index.html renderList | robot, funkce | funguje |
| 20 | Hledání písně | Skladby – pole Hledat | psát do pole | filtruje název i interpreta, bez háčků | index.html filter | funkce, novacek, zlobil | funguje |
| 21 | Řazení: podle interpreta / A–Z / nejhranější | Skladby – přepínač | klik na volbu | seznam se přeřadí | index.html #sort | funkce | funguje |
| 22 | Abecední rejstřík | Skladby – písmena A–Z | klik na písmeno | skočí na písně od písmene | index.html #alpha | funkce | funguje |
| 23 | Filtr podle interpreta (panel Nejhranější) | Skladby – pravý panel | klik na interpreta | jen jeho písně, znovu klik zruší | index.html topArtists/afChip | funkce | funguje |
| 24 | Nejhranější ze Skladeb / naposledy přidané | Skladby – pravý panel | klik na píseň | otevře píseň | index.html quick | funkce | funguje |
| 25 | Nová písnička | Skladby – + Nová písnička | klik → vyplnit → Uložit | píseň přibude do Skladeb | index.html newSong/doSave | funkce, novacek, mobil | funguje |
| 26 | Písnička z odkazu | Skladby – + Z odkazu (okno) | vložit odkaz / text → Zpracovat → Uložit | načte název, interpreta a akordy | index.html linkModal | funkce, muzikant | funguje |
| 27 | Vložit text písně (záložka Vložit text) | okno Z odkazu – Vložit text | vložit text s akordy → Zpracovat | rozpozná akordy nad textem i [Am] | index.html lPasteGo | funkce, muzikant, zlobil | chyba (oprava 12) |
| 28 | Tlačítko do prohlížeče (+ Do zpěvníku) | okno Z odkazu – Tlačítko do prohlížeče | přetáhnout do záložek, kliknout na stránce s písní | otevře zpěvník s písní k uložení | index.html bmLink | jen ručně (vyžaduje cizí web) | neověřeno – vyžaduje cizí web, jen ručně |
| 29 | Import TXT / PDF | Skladby – Importovat (TXT, PDF) | vybrat soubor | písně se přidají | index.html #imp | funkce, muzikant | funguje |
| 30 | Úložiště / zdroj písní (složka) | Skladby – Úložiště (okno) | připojit složku, přejmenovat, exportovat, smazat | písně ve složce .txt | index.html cfgModal | jen ručně (výběr složky nejde v neviditelném prohlížeči); reviewer | neověřeno – výběr složky v neviditelném prohlížeči nejde; možná ztráta při přejmenování velikostí písmen (nejisté) |
| 31 | Koš (obnovení smazaných) | Skladby – Úložiště/Koš | otevřít koš → obnovit | smazaná píseň se vrátí | index.html trashModal | funkce, zlobil | chyba (oprava 2) |
| 32 | Seznam zpěvníků | záložka Zpěvníky | klik Zpěvníky | karty zpěvníků, prázdný stav | index.html booksHome | funkce, novacek | funguje |
| 33 | Nový zpěvník | Zpěvníky – + Nový zpěvník | název → Vytvořit | zpěvník přibude | index.html addBook/nbLocal | funkce, novacek | funguje |
| 34 | Otevřít zpěvník / zpět na seznam | Zpěvníky – karta | klik na kartu; ← Zpět | písně zpěvníku | index.html bookCards/backBooks | funkce | funguje |
| 35 | Přidat do zpěvníku ze Skladeb | Zpěvník – + Přidat ze Skladeb (okno) | vybrat písně → Přidat vybrané | písně ve zpěvníku | index.html pickModal | funkce | funguje |
| 36 | Do zpěvníku… (z písně) | píseň – Do zpěvníku… | vybrat zpěvník / vytvořit nový | píseň se přidá do zpěvníku | index.html copyModal | funkce, novacek | funguje |
| 37 | Odebrat ze zpěvníku | píseň ve zpěvníku – Odebrat ze zpěvníku | klik | píseň zmizí ze zpěvníku, ve Skladbách zůstane | index.html rmList | funkce | funguje |
| 38 | Smazat zpěvník / přejmenovat | Zpěvník – nastavení karty | klik | zpěvník zmizí, písně zůstanou | index.html cfRemove/cfName | funkce, zlobil | funguje |
| 39 | Export zpěvníku / písně (Word, PDF, TXT, záloha) | Zpěvník – Export; píseň – Export (okno) | formát → Exportovat | stáhne se soubor ve zvoleném formátu | index.html expModal/expGo | funkce | chyba (oprava 20) |
| 40 | Zobrazení písně s akordy | píseň | klik na píseň v seznamu | text, akordy nad slabikami, diagramy | index.html render/#out | funkce, muzikant | chyba (oprava 1) |
| 41 | Rozpoznání akordů | píseň / editor | text s akordy | akordy obarvené, slova nezaměněná za akordy | index.html parse/tokChord/splitGlued | muzikant, reviewer, funkce | chyba (oprava 5) |
| 42 | Transpozice | píseň – Transpozice −/+ , šipky ↑↓ | klik / klávesa | akordy o půltón, basový tón také, zpět = původní | index.html tDn/tUp/fmt | funkce, muzikant | chyba (oprava 13) |
| 43 | Kapodastr | píseň – Kapodastr −/+ | klik | hmaty se přepočítají, zní stejně | index.html cDn/cUp | funkce, muzikant | funguje |
| 44 | Vynulovat posun a kapodastr | píseň – Vynulovat | klik | transpozice i kapodastr 0 | index.html #reset | funkce | funguje |
| 45 | Tónina (původně / zní / hraješ) | píseň – Kapodastr a tónina | samo | správné tóniny podle akordů | index.html keyOf | muzikant | funguje |
| 46 | Česká / anglická notace (H,B / B,Bb) | píseň – přepínač notace | klik | H↔B, B↔Bb všude stejně | index.html #nota | muzikant, funkce | funguje |
| 47 | Posuvky auto / ♯ / ♭ | píseň – přepínač | klik | akordy s křížky nebo béčky | index.html #acc | muzikant | chyba (oprava 23) |
| 48 | Velikost písma A−/A+ | píseň | klik | písmo menší/větší, akordy drží nad slabikou | index.html fsDn/fsUp | funkce, muzikant, mobil | funguje |
| 49 | Jen text (skrýt akordy) | píseň – Jen text | klik | akordy zmizí / vrátí se | index.html #hide | funkce | funguje |
| 50 | Automatický posun | píseň – ▶ Auto posun, rychlost, Začít za | klik, posuvník, výběr zpoždění | text se plynule posouvá, zpoždění s odpočtem | index.html play/speed/delay | funkce, muzikant | funguje |
| 51 | Vlastní zpoždění posunu | píseň – Začít za – Vlastní… | výběr Vlastní… → okno | nastaví vlastní počet sekund | index.html delayModal | funkce | funguje |
| 52 | Další / předchozí písnička | píseň – šipky, klávesy ← → mezerník | klik / klávesa | otevře sousední píseň | index.html goSong/navState | funkce, pristupnost | funguje |
| 53 | Zpět na seznam (na místo, kde jsem skončil) | píseň – ← Zpět na seznam | klik | seznam na stejném místě, píseň zvýrazněná | index.html back/backToSpot | funkce | funguje |
| 54 | Klik na interpreta | píseň – jméno interpreta | klik | Skladby filtrované podle interpreta | index.html showArtist | funkce | funguje |
| 55 | Diagramy akordů v písni | píseň – Akordy v písni | samo | diagramy hmatů použitých akordů | index.html songDg | muzikant | funguje |
| 56 | Metronom u písně | píseň – Metronom (smDn/smUp/smPlay/smTap/smMute) | klik | tempo písně, ťukání, ztlumení | index.html sm* | funkce | funguje |
| 57 | YouTube přehrávač a hlasitost | píseň s {youtube:} | samo / posuvník hlasitosti | přehrávač vpravo, hlasitost se uloží | index.html ytv/ytVol | funkce (zástupný YouTube) | neověřeno – zástupný YouTube nevytvoří přehrávač (chyba testu), #ytBox s hlasitostí se ukáže |
| 58 | Tisk písně | píseň – Tisk | klik | tisková verze (bez ovládání) | index.html #print | funkce (tiskové CSS), muzikant | funguje |
| 59 | Upravit píseň | píseň – Upravit | klik → změnit → Uložit | změny se uloží | index.html editBtn/doSave | funkce, novacek | chyba (oprava 4) |
| 60 | Editor: Akordy klikáním | editor – Akordy klikáním | vybrat akord, kliknout na písmeno | akord se vloží nad slabiku | index.html cEdit/palette | funkce, muzikant | funguje |
| 61 | Editor: Text | editor – Text | psát do pole | text s akordy | index.html eBody | funkce | chyba (oprava 11) |
| 62 | Převést [akordy] nad řádky | editor – tlačítko | klik | [Am] uvnitř textu → akordy nad řádky | index.html eInline | muzikant, funkce | chyba (oprava 12) |
| 63 | Neuložené změny (Uložit / Zahodit) | editor → odchod jinam | změnit a odejít | okno Neuložené změny | index.html unsavedModal | funkce, zlobil, mobil | chyba (oprava 4) |
| 64 | Smazat píseň (dva kliky, do koše) | píseň – Smazat / editor – Smazat písničku | klik, „Opravdu smazat? Klikni znovu“ | píseň do koše | index.html deleteSong | funkce, zlobil | chyba (oprava 2) |
| 65 | Odkaz YouTube v editoru | editor – Odkaz na YouTube | vložit odkaz → Uložit | přehrávač u písně | index.html eYt | funkce | neověřeno – zástupný YouTube (chyba testu) |
| 66 | Nastavení písně se pamatuje | píseň | transpozice, kapodastr, tempo, sloupce | po znovuotevření stejné | index.html kapo-songs | funkce | chyba (oprava 8) |
| 67 | Režim soustředění | píseň – Režim soustředění / klávesa F | klik | celá obrazovka jen s písní, hodiny | index.html openFocus | robot, funkce, muzikant | chyba (oprava 10) |
| 68 | Soustředění: posun, rychlost, zpoždění | soustředění – ▶ Posun, −/+ | klik | plynulý posun | index.html fPlay/fSpeed/fDelay | funkce | chyba (oprava 10) |
| 69 | Soustředění: sloupce, písmo, jen text, metronom | soustředění – Sloupce, A−/A+, Jen text, ♩ | klik | rozvržení se změní | index.html fCols/fFs/fHide/fMet | funkce | chyba (oprava 10) |
| 70 | Soustředění: další / předchozí píseň, zavřít | soustředění – šipky, Zavřít ✕, Esc | klik / klávesa | sousední píseň / zavře | index.html fPrevS/fNextS/fClose | funkce, pristupnost | funguje |
| 71 | Akordy – Hmaty (hledání, tón, druh) | záložka Akordy – Hmaty | hledat akord, klik na tón a druh | diagram hmatu, zvuk | index.html chFind/pRoot/pQual | funkce, muzikant | funguje |
| 72 | Akordy – Přechody | Akordy – Přechody | klik | tabulka přechodů s ozdobami, přehrání | index.html OZ | muzikant | funguje |
| 73 | Akordy – Ozdoby akordů | Akordy – Ozdoby | klik, přehrát | taby ozdob, zvuk | index.html OZ_ORN | muzikant | funguje |
| 74 | Ladička | záložka Ladička | Zapnout ladičku, A4 −/+ | poslouchá mikrofon, ukazuje tón a odchylku | index.html micBtn/a4 | funkce (bez mikrofonu), muzikant | neověřeno – bez mikrofonu, ovládání reaguje |
| 75 | Metronom (záložka) | záložka Metronom | Spustit, −/+, posuvník, Ťukni, takty | tiká, tempo, takt; mezerník spustí/zastaví | index.html metBtn/bpm/tap/meter | funkce | funguje |
| 76 | Vzhled (motivy) | levý panel – Vzhled (okno) | výběr motivu | barvy aplikace se změní | index.html skinModal | funkce, designer | funguje |
| 77 | Světlý / tmavý / podle systému | okno Vzhled – přepínač | klik | světlý nebo tmavý vzhled | index.html #theme | funkce, designer | chyba (oprava 31) |
| 78 | Skrýt levý panel | záhlaví – tlačítko vlevo | klik | panel se schová / ukáže | index.html sideTgl | funkce | funguje |
| 79 | Data a záloha (okno) | levý panel – Data a záloha | klik | přehled, kde jsou data | index.html dataModal | funkce | funguje |
| 80 | Stáhnout zálohu (JSON) | okno Data a záloha | klik | stáhne se záloha | index.html bkup | funkce | funguje |
| 81 | Obnovit ze zálohy | okno Data a záloha – Obnovit | vybrat soubor JSON | data se nahradí zálohou | index.html restore | funkce, zlobil | chyba (oprava 3) |
| 82 | Záloha pro GitHub / zkontrolovat | okno Data a záloha | klik | stáhne zpevnik-online.json / zkontroluje | index.html bkupGh/ghCheck | funkce | funguje |
| 83 | Co je nového (verze) | levý panel – Verze | klik | okno s historií změn | index.html verModal | funkce | funguje |
| 84 | Nápověda (Jak to funguje) | editor – ikona ? | klik | okno s nápovědou | index.html helpModal | funkce | funguje |
| 85 | Klávesové zkratky | píseň / metronom | ← → mezerník ↑ ↓ + − F Esc | další píseň, transpozice, rychlost, soustředění | index.html keydown (ř. ~3016) | funkce, pristupnost | chyba (oprava 15) |
| 86 | Telefon: spodní lišta a úpravy pro mobil | šířka do 760 px | otevřít na telefonu | spodní lišta, nic se neschová za lištu | index.html @media 760 | mobil, kontrola | chyba (oprava 9) |
| 87 | Nový vzhled: záložky s pilulkou | novy/ – záhlaví | klik na záložku | pilulka se natáhne, obsah se přepne | app/src/App.jsx Tabs | robot, funkce, designer | chyba (oprava 19) |
| 88 | Nový vzhled: hodiny a kalendář v záhlaví | novy/ – záhlaví vpravo | klik; znovu = zavřít (jiný zvuk) | otevře/zavře kalendář | app/src/App.jsx | robot, funkce | funguje |
| 89 | Nový vzhled: levý panel s akcemi | novy/ – levý panel | Hledat, Nová písnička, Z odkazu, Data, vzhled | provede akci ve stránce | app/src/App.jsx Rail | funkce, pristupnost | chyba (oprava 4) |
| 90 | Nový vzhled: schovat / ukázat panel | novy/ – záliv s šipkou | klik | panel se schová, obsah se roztáhne | app/src/App.jsx | robot, funkce | funguje |
| 91 | Nový vzhled: Nastavení | novy/ – ozubené kolo | klik; volby | vzhled, barva, vzhled stránek, kytary, úvod, zvuky | app/src/Settings.jsx | funkce, designer | chyba (oprava 27) |
| 92 | Nový vzhled: barevné motivy a vzhled stránek | novy/ Nastavení | klik na barvu / motiv | barvy rozhraní i stránek | app/src/Settings.jsx, index.html embed | funkce, designer | funguje |
| 93 | Nový vzhled: zvuky rozhraní | novy/ Nastavení – Zvuky | zapnout, hlasitost, vyzkoušet | jemné zvuky | app/src/uisound.js | funkce (jen že nepadá) | funguje |
| 94 | Nový vzhled: spodní lišta a Více (mobil) | novy/ na telefonu | klik na Více | nabídka všech záložek a akcí | app/src/App.jsx | mobil | funguje |
| 95 | Nový vzhled: klik vedle okna ho zavře | novy/ – okno otevřené | klik do záhlaví/panelu | okno se zavře | app/src/App.jsx, index.html zpCloseModals | funkce | funguje |
| 96 | Nový vzhled: režim soustředění skryje rozhraní | novy/ – píseň – soustředění | klik | záhlaví a panel zmizí | app/src/App.jsx zpFocus | funkce | funguje |
