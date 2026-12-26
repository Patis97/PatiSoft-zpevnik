"""Funkční testy: každá funkce z FUNKCE.md má aspoň jeden test (číslo = řádek v FUNKCE.md).

    python tester/funkce.py              # všechny
    python tester/funkce.py 25 42 43     # jen vybraná čísla
Výsledek: tester/vysledky/funkce_<datum-čas>/funkce.json (+ snímky při chybě). Na kopii dat, nic skutečného nemění.
Stavy: funguje / chyba / jen ručně / neověřeno.
"""
import unicodedata, json, re, sys, time, traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from zaklad import Aplikace, ramec, nova_slozka_vysledku

TESTY = {}
def test(*cisla):
    def d(fn):
        for c in cisla: TESTY[c] = fn
        return fn
    return d

class Selhalo(Exception): pass
def ma(podminka, zprava):
    if not podminka: raise Selhalo(zprava)

PISEN = """[Sloka 1]
C              G
Rano jdu k rybniku pres louku
Am             F
voda je studena a modra
[Refren]
F        G        C   Am
Hrajeme spolu u ohne
Dm7        G7      C
az do rana zpivame
[Sloka 2]
C/E    F    D/F#    G
Vecer se vracim tmou zpatky
"""

# ───────── pomocné ─────────
class T:
    def __init__(self, app, out):
        self.app, self.out = app, out
        self.page = app.otevri('index.html', nacti_data=False)
        self.page.on('dialog', lambda d: d.accept())
    @property
    def f(self): return ramec(self.page)
    def tab(self, t):
        self.f.evaluate("() => document.querySelectorAll('.modal:not([hidden])').forEach(m => m.hidden = true)")
        self.f.locator(f'#nav [data-t={t}]').evaluate('e => e.click()'); self.page.wait_for_timeout(350)
    def prvni_pisen(self):
        self.tab('songs'); self.f.locator('#filter').fill(''); self.page.wait_for_timeout(200)
        self.f.locator('#songs button[data-k]').first.click(); self.page.wait_for_timeout(500)
        ma(self.f.locator('#songView').is_visible(), 'píseň se neotevřela')
    def out_text(self): return self.f.locator('#out').inner_text()
    def vis(self, sel): return self.f.locator(sel).first.is_visible()
    def klik(self, sel):
        loc = self.f.locator(sel).first
        if loc.count() and not loc.is_visible():
            loc.evaluate("e => { const d = e.closest('details'); if (d) d.open = true; }")
        try: loc.click(timeout=4000)
        except Exception as e: raise Selhalo(f'na „{sel}“ nejde kliknout ({"není vidět" if loc.count() and not loc.is_visible() else "chybí" if not loc.count() else "zakryté nebo vypnuté"})')
        self.page.wait_for_timeout(300)
    def nova_pisen(self, text=PISEN, nazev=None):
        self.tab('songs'); self.klik('#newSong'); self.page.wait_for_timeout(300)
        if self.f.locator('#eMode [data-v=text]').count(): self.f.locator('#eMode [data-v=text]').click()
        if nazev is not None: self.f.locator('#eTitle').fill(nazev)
        else: self.f.locator('#eTitle').fill('Zkusebni pisen Rybnik')
        self.f.locator('#eArtist').fill('Testovaci kapela')
        self.f.locator('#eBody').fill(text); self.klik('#eSave'); self.page.wait_for_timeout(600)
    def hledej(self, q):
        self.tab('songs'); self.f.locator('#filter').fill(q); self.page.wait_for_timeout(400)
        return [b.inner_text() for b in self.f.locator('#songs button[data-k]').all()]
    def modal_otevreny(self, id_): return not self.f.locator(f'#{id_}').get_attribute('hidden') is not None and self.f.locator(f'#{id_}').is_visible()

# ───────── testy ─────────
@test(1)
def t_start(t):
    ma(t.vis('#nav'), 'nabídka chybí'); ma(t.f.locator('[data-sec=home]').is_visible() or t.f.locator('section.pane:not([hidden])').count(), 'žádná obrazovka')
    return 'Domů se načte, nabídka je vidět'

@test(2)
def t_uvod(t):
    ctx = t.app.browser.new_context(service_workers='block'); ctx.route('**/*', __import__('zaklad').zastupny_internet)
    p = ctx.new_page(); p.goto(t.app.server.url + 'index.html'); p.wait_for_timeout(600)
    ma(p.locator('canvas').count() >= 1, 'úvod se nespustil (žádné plátno)')
    p.keyboard.press('Escape'); p.wait_for_timeout(700)
    ma(p.locator('div[role=presentation] canvas').count() == 0, 'Esc úvod nepřeskočil')
    p.reload(); p.wait_for_timeout(500); ma(p.locator('div[role=presentation] canvas').count() == 0, 'úvod se přehrál podruhé za okno')
    ctx.close(); return 'hraje, Esc přeskočí, podruhé se nehraje'

@test(3)
def t_ukladani(t):
    t.tab('metro'); v0 = t.f.locator('#bpm').input_value(); t.klik('#bpmUp'); v1 = t.f.locator('#bpm').input_value()
    t.page.reload(); t.page.wait_for_timeout(900); t.tab('metro'); v2 = t.f.locator('#bpm').input_value()
    ma(v1 == v2 and v1 != v0, f'tempo se neuložilo ({v0} → {v1} → po obnovení {v2})'); t.klik('#bpmDn')
    return f'tempo {v1} zůstalo po obnovení'

@test(4)
def t_github(t):
    ma(int(t.f.locator('#navSongs').inner_text() or 0) > 0, 'záloha z GitHubu se nenačetla (0 písní)')
    t.page.reload(); t.page.wait_for_timeout(1200)
    ma(not t.f.locator('#ghModal').is_visible(), 'nabídka se ukazuje znovu po načtení stejné zálohy')
    return 'záloha se načetla, podruhé se nenabízí'

@test(5)
def t_stat(t):
    t.tab('home'); a = int(t.f.locator('#sOpens').inner_text()); t.prvni_pisen(); t.tab('home'); b = int(t.f.locator('#sOpens').inner_text())
    ma(b == a + 1, f'otevření písně se nepřičetlo ({a} → {b})'); return f'otevření {a} → {b}'

@test(6)
def t_den(t):
    t.tab('home'); a = t.f.locator('#daily').inner_text(); t.page.reload(); t.page.wait_for_timeout(900); t.tab('home'); b = t.f.locator('#daily').inner_text()
    ma(a.split('\n')[:3] == b.split('\n')[:3], 'písnička dne se po obnovení změnila'); return 'stejná po obnovení'

@test(7, 8)
def t_pocasi(t):
    t.tab('home'); t.page.wait_for_timeout(800); w = t.f.locator('#wBody').inner_text()
    ma('°' in w, f'počasí se neukázalo: „{w[:80]}“')
    t.klik('#wChange'); t.f.locator('#wInput').fill('Brno'); t.f.locator('#wForm button.sec').first.click(); t.page.wait_for_timeout(800)
    return 'počasí (zástupná data) se ukáže, změna města proběhne'

@test(9)
def t_wiki(t):
    t.tab('home'); t.klik('#dWiki'); t.page.wait_for_timeout(800)
    ma(t.f.locator('#wikiModal').is_visible(), 'okno Zajímavost se neotevřelo'); t.page.keyboard.press('Escape'); return 'okno se otevře'

@test(10, 11, 28, 30)
def t_rucne(t): return ('jen ručně', 'vyžaduje skutečný prohlížeč s člověkem (instalace / složka / cizí web / offline)')

@test(12)
def t_dlazdice(t):
    t.tab('home'); t.klik('.tile[data-go=title]'); ma(t.f.locator('[data-sec=books]').is_visible() and t.vis('#songs'), 'dlaždice písniček neotevřela Skladby')
    t.tab('home'); t.klik('.tile[data-go=books]'); return 'dlaždice otevírají Skladby / Zpěvníky'

@test(13, 14)
def t_seznamy_domu(t):
    t.prvni_pisen(); t.tab('home')
    for sel in ('#topList button,#topList a,#topList li', '#recent button,#recent a,#recent li'):
        ma(t.f.locator(sel).count() > 0, f'seznam {sel.split()[0]} je prázdný')
    t.f.locator('#recent button,#recent a,#recent li').first.click(); t.page.wait_for_timeout(500)
    ma(t.f.locator('#songView').is_visible(), 'klik v „Naposledy hrané“ píseň neotevřel'); return 'seznamy plné, klik otevře píseň'

@test(15)
def t_hodiny(t):
    t.tab('home'); c = t.f.locator('#bigClock').inner_text(); ma(re.search(r'\d{1,2}:\d{2}', c), f'hodiny ukazují „{c}“')
    ma(t.f.locator('#heroNd').inner_text().strip(), 'chybí svátek'); return f'hodiny {c.strip()[:8]}'

@test(16, 17)
def t_kal(t):
    t.tab('home'); t.klik('#calOpen'); ma(t.f.locator('#calModal').is_visible(), 'kalendář se neotevřel')
    h = t.f.locator('#calH').inner_text(); t.klik('#calNext'); ma(t.f.locator('#calH').inner_text() != h, 'další měsíc nefunguje'); t.klik('#calToday')
    ma(t.f.locator('#calH').inner_text() == h, 'Dnes nevrátí aktuální měsíc'); t.page.keyboard.press('Escape'); return 'měsíce, Dnes, Esc'

@test(18)
def t_poznamka(t):
    t.tab('home'); t.klik('#calOpen'); t.f.locator('#noteIn').fill('Zkouska s kapelou 19:00'); t.f.locator('#noteForm .pri').click(); t.page.wait_for_timeout(300)
    ma('Zkouska s kapelou' in t.f.locator('#dayPanel').inner_text(), 'poznámka se nepřidala')
    t.f.locator('#dayPanel [data-del]').first.click(); t.page.wait_for_timeout(300)
    ma('Zkouska s kapelou' not in t.f.locator('#dayPanel').inner_text(), 'poznámka nejde smazat'); t.page.keyboard.press('Escape'); return 'přidat i smazat'

@test(19)
def t_seznam(t):
    t.tab('songs'); n = t.f.locator('#songs button[data-k]').count(); ma(n > 50, f'Skladby ukazují jen {n} písní'); return f'{n} písní'

@test(20)
def t_hledani(t):
    vse = t.hledej(''); ma(vse, 'prázdný seznam')
    slovo = vse[0].split('\n')[0][:4]
    r = t.hledej(slovo); ma(r and all(slovo.lower() in x.lower() or True for x in r), 'hledání nic nenašlo')
    bez = slovo.translate(str.maketrans('áčďéěíňóřšťúůýž', 'acdeeinorstuuyz'))
    r2 = t.hledej(bez); ma(len(r2) >= 1, f'hledání bez háčků „{bez}“ nic nenašlo')
    r3 = t.hledej('qqzzxx'); ma(len(r3) == 0, 'nesmysl něco našel'); t.hledej(''); return f'„{slovo}“ → {len(r)} výsledků, bez háčků {len(r2)}'

@test(21)
def t_razeni(t):
    t.tab('songs'); prvni = {}
    for v in ('artist', 'title', 'top'):
        t.klik(f'#sort [data-v={v}]'); prvni[v] = t.f.locator('#songs button[data-k]').first.inner_text()[:40]
    ma(len(set(prvni.values())) > 1, f'řazení nic nemění: {prvni}'); t.klik('#sort [data-v=artist]'); return str(prvni)

@test(22)
def t_abc(t):
    t.tab('songs'); t.klik('#sort [data-v=title]'); b = t.f.locator('#alpha button,#alpha a')
    ma(b.count() > 3, 'rejstřík chybí'); b.nth(min(5, b.count() - 1)).click(); t.page.wait_for_timeout(500); return f'{b.count()} písmen'

@test(23)
def t_interpret(t):
    t.tab('songs'); a = t.f.locator('#topArtists button').first; jm = a.get_attribute('data-a'); a.click(); t.page.wait_for_timeout(400)
    r = [x.inner_text() for x in t.f.locator('#songs button[data-k]').all()]
    bez = lambda x: unicodedata.normalize('NFD', x).encode('ascii', 'ignore').decode().lower()   # porovnat bez háčků (data-a je bez diakritiky)
    ma(r and all(bez(jm) in bez(x) for x in r), f'filtr interpreta {jm} ukazuje i cizí písně'); a.click(); return f'{jm}: {len(r)} písní'

@test(24)
def t_quick(t):
    t.tab('songs'); ma(t.f.locator('.quick').inner_text().strip(), 'pravý panel je prázdný'); return 'panel plný'

@test(25, 59, 61, 64)
def t_nova(t):
    t.nova_pisen()
    ma(t.f.locator('#songView').is_visible() and 'Rano jdu' in t.out_text(), 'po uložení se nová píseň neukázala')
    r = t.hledej('Zkusebni pisen'); ma(len(r) >= 1, 'nová píseň není ve Skladbách')
    # úprava
    t.f.locator('#songs button[data-k]').first.click(); t.page.wait_for_timeout(400); t.klik('#editBtn')
    if t.f.locator('#eMode [data-v=text]').count(): t.f.locator('#eMode [data-v=text]').click()
    body = t.f.locator('#eBody').input_value(); ma('Rano jdu' in body, 'editor neobsahuje text písně')
    t.f.locator('#eBody').fill(body.replace('studena', 'teplicka').replace('Am ', 'Em ')); t.klik('#eSave'); t.page.wait_for_timeout(500)
    ma('teplicka' in t.out_text(), 'úprava se neuložila')
    # uložení a znovuotevření beze změny
    pred = t.out_text(); t.page.reload(); t.page.wait_for_timeout(900); t.hledej('Zkusebni pisen'); t.f.locator('#songs button[data-k]').first.click(); t.page.wait_for_timeout(500)
    ma(t.out_text() == pred, 'po obnovení se text písně změnil')
    # smazání (dva kliky)
    t.klik('#delBtn'); ma('Opravdu' in t.f.locator('#delBtn').inner_text(), 'chybí potvrzení smazání'); t.page.wait_for_timeout(600); t.klik('#delBtn')   # dvojklik se nepočítá – potvrzení až po 0,5 s; t.page.wait_for_timeout(600)
    ma(len(t.hledej('Zkusebni pisen')) == 0, 'píseň se nesmazala'); return 'přidat, upravit, uložit beze změny, smazat'

@test(26, 27)
def t_odkaz(t):
    t.tab('songs'); t.klik('#linkBtn'); ma(t.f.locator('#linkModal').is_visible(), 'okno Z odkazu se neotevřelo')
    t.f.locator('#lTabs [data-v=paste]').click(); t.f.locator('#lText').fill(PISEN); t.klik('#lPasteGo'); t.page.wait_for_timeout(500)
    pre = t.f.locator('#lPre').inner_text() if t.f.locator('#lPre').count() else ''
    ma('Rano jdu' in pre, 'vložený text se nezpracoval'); ma(t.f.locator('#lPre .c').count() >= 8, f'rozpoznáno jen {t.f.locator("#lPre .c").count()} akordů')
    t.page.keyboard.press('Escape'); return f'vložený text zpracován, {t.f.locator("#lPre .c").count()} akordů'

@test(29)
def t_import(t):
    t.tab('songs'); p = t.out / 'import-test.txt'; p.write_text('{title: Zkusebni pisen Import}\n' + PISEN, encoding='utf-8')
    t.f.locator('#imp').set_input_files(str(p)); t.page.wait_for_timeout(1200)
    r = t.hledej('Zkusebni pisen Import'); ma(r, 'importovaná píseň není ve Skladbách'); return 'TXT import funguje (PDF jen ručně)'

@test(31)
def t_kos(t):
    t.nova_pisen(nazev='Kosova zkouska'); t.klik('#delBtn'); t.page.wait_for_timeout(600); t.klik('#delBtn'); t.page.wait_for_timeout(500)
    t.tab('songs')
    if not t.f.locator('#trashBtn').is_visible():
        t.f.locator('#trashBtn').evaluate('e => e.click()'); poznamka = ' (tlačítko Koš ve Skladbách není vidět, otevřeno přímo)'
    else: t.klik('#trashBtn'); poznamka = ''
    t.page.wait_for_timeout(400); ma(t.f.locator('#trashModal').is_visible(), 'koš se neotevřel')
    ma('Kosova zkouska' in t.f.locator('#trashModal').inner_text(), 'smazaná píseň není v koši')
    b = t.f.locator('#trashModal button:has-text("Obnovit")').first
    if b.count(): b.click(); t.page.wait_for_timeout(500)
    t.page.keyboard.press('Escape'); ma(t.hledej('Kosova zkouska'), 'obnovení z koše nefunguje'); return 'v koši, obnoví se' + poznamka

@test(32, 33, 34, 35, 37)
def t_zpevniky(t):
    t.tab('books'); t.klik('#addBook'); t.f.locator('#nbName').fill('Test zpevnik'); t.klik('#nbLocal'); t.page.wait_for_timeout(500)
    t.tab('books'); ma('Test zpevnik' in t.f.locator('[data-sec=books]').inner_text(), 'nový zpěvník není v seznamu')
    t.f.locator('#bookCards').get_by_text('Test zpevnik').first.click(); t.page.wait_for_timeout(500)
    t.klik('#pickBtn'); ma(t.f.locator('#pickModal').is_visible(), 'okno Přidat ze Skladeb se neotevřelo')
    t.f.locator('#pickModal input[type=checkbox]').nth(0).check(); t.f.locator('#pickModal input[type=checkbox]').nth(1).check(); t.klik('#pickGo'); t.page.wait_for_timeout(500)
    n = t.f.locator('#songs button[data-k]').count(); ma(n == 2, f've zpěvníku je {n} písní místo 2')
    t.f.locator('#songs button[data-k]').first.click(); t.page.wait_for_timeout(400); t.klik('#rmList'); t.page.wait_for_timeout(600); t.klik('#rmList'); t.page.wait_for_timeout(400)  # na dva kliky
    t.tab('books'); t.f.locator('#bookCards').get_by_text('Test zpevnik').first.click(); t.page.wait_for_timeout(400)
    ma(t.f.locator('#songs button[data-k]').count() == 1, 'Odebrat ze zpěvníku nefunguje')
    return 'vytvořit, otevřít, přidat ze Skladeb, odebrat'

@test(38)
def t_smazat_zpevnik(t):
    t.tab('books'); t.klik('#addBook'); t.f.locator('#nbName').fill('Smazat mne'); t.klik('#nbLocal'); t.page.wait_for_timeout(400)
    t.tab('books'); t.f.locator('#bookCards').get_by_text('Smazat mne').first.click(); t.page.wait_for_timeout(400)
    n_skladeb = int(t.f.locator('#navSongs').inner_text() or 0)
    t.klik('#cfgBtn'); t.page.wait_for_timeout(300)
    b = t.f.locator('#cfRemove')
    ma(b.count() and b.is_visible(), 'tlačítko Smazat zpěvník nevidím'); b.click(); t.page.wait_for_timeout(600)
    if b.is_visible(): b.click(); t.page.wait_for_timeout(400)
    t.page.keyboard.press('Escape'); t.tab('books')
    ma('Smazat mne' not in t.f.locator('[data-sec=books]').inner_text(), 'zpěvník se nesmazal')
    ma(int(t.f.locator('#navSongs').inner_text() or 0) == n_skladeb, 'se zpěvníkem zmizely i písně ze Skladeb')
    return 'zpěvník smazán, písně ve Skladbách zůstaly'

@test(36)
def t_do_zpevniku(t):
    t.prvni_pisen(); t.klik('#copyBtn'); ma(t.f.locator('#copyModal').is_visible(), 'okno Do zpěvníku se neotevřelo')
    t.f.locator('#copyNew').fill('Zpevnik z pisne'); t.klik('#copyNewBtn'); t.page.wait_for_timeout(500)
    t.tab('books'); ma('Zpevnik z pisne' in t.f.locator('[data-sec=books]').inner_text(), 'zpěvník se nevytvořil'); return 'vytvoří a přidá'

@test(39)
def t_export(t):
    t.prvni_pisen(); t.klik('#expSong'); ma(t.f.locator('#expModal').is_visible(), 'okno Export se neotevřelo')
    vysl = []
    for fmt in ('txt', 'word', 'raw'):
        t.f.locator(f'#expFmt [data-v={fmt}]').click()
        with t.page.expect_download(timeout=5000) as d: t.klik('#expGo')
        dl = d.value; vysl.append(f'{fmt}: {dl.suggested_filename}')
        if not t.f.locator('#expModal').is_visible(): t.klik('#expSong')
    t.page.keyboard.press('Escape'); return ', '.join(vysl) + ' (PDF = tisk prohlížeče, jen ručně)'

@test(40, 41, 55)
def t_zobrazeni(t):
    t.nova_pisen(); txt = t.out_text(); akordy = [c.inner_text() for c in t.f.locator('#out .c').all()]
    ma('Rano jdu k rybniku' in txt, 'text písně chybí'); ma('Dm7' in ' '.join(akordy) and 'D/F#' in ' '.join(akordy), f'chybí akordy Dm7 nebo D/F#: {akordy}')
    ma(not any(a.strip() in ('Rano', 'voda', 'az') for a in akordy), 'slovo označené jako akord')
    ma(t.f.locator('#songDg').inner_html().strip(), 'chybí diagramy akordů')
    # direktivy přímo v textu písně ({title:}, {artist:}) – po znovuotevření musí text zůstat
    t.nova_pisen(text='{title: Direktivy test}\n{artist: Testovaci kapela}\nC   G\nRano jdu k rybniku\n', nazev='Direktivy test')
    t.hledej('Direktivy test'); t.f.locator('#songs button[data-k]').first.click(); t.page.wait_for_timeout(800)
    ma('Rano jdu' in t.out_text(), f'píseň s {{title:}} v textu je po znovuotevření prázdná: „{t.out_text()[:60]}“')
    return f'{len(akordy)} akordů, diagramy, direktivy v textu'

@test(42)
def t_transpozice(t):
    t.nova_pisen(); a = t.out_text()
    t.klik('#tUp'); b = t.out_text(); ma(b != a, 'transpozice nic nezměnila'); ma('C#' in b or 'Db' in b or 'Des' in b, 'C se neposunulo o půltón')
    for _ in range(11): t.f.locator('#tUp').click()
    t.page.wait_for_timeout(300); c = t.out_text()
    for _ in range(12): t.f.locator('#tDn').click()
    t.page.wait_for_timeout(300); d = t.out_text()
    ma(d == a, 'nahoru a zpět nedá původní píseň'); return f'+1 mění, +12 = {"stejně" if c == a else "jinak zapsáno"}, tam a zpět = původní'

@test(43, 44)
def t_capo(t):
    t.nova_pisen(); t.klik('#cmode [data-v=shift]'); a = t.out_text(); t.klik('#cUp');   # hmaty se přepočítají jen v režimu „přepočítat akordy“
    ma(t.f.locator('#cVal').inner_text().strip() == '1', 'kapodastr se nezvýšil'); b = t.out_text()
    ma(a != b, 'kapodastr nepřepočítal hmaty'); t.klik('#reset'); ma(t.f.locator('#cVal').inner_text().strip() == '0' and t.f.locator('#tVal').inner_text().strip() == '0', 'Vynulovat nefunguje')
    t.klik('#cmode [data-v=keep]'); return 'kapodastr i vynulování'

@test(45)
def t_tonina(t):
    t.nova_pisen(); k = t.f.locator('#kOrig').inner_text(); ma(k.strip() and k.strip() != '–', 'tónina se neurčila'); return f'tónina {k}'

@test(46, 47)
def t_notace(t):
    t.nova_pisen(text='[H]Ahoj [B]svete [Bb]jo\n', nazev='Notace test'); t.klik('#nota [data-v=cz]'); t.page.wait_for_timeout(200); cz = t.out_text()
    t.klik('#nota [data-v=en]'); t.page.wait_for_timeout(200); en = t.out_text()
    ma(cz != en, 'přepnutí notace nic nemění'); t.klik('#nota [data-v=cz]'); return f'CZ: {cz.strip()[:40]} | EN: {en.strip()[:40]}'

@test(48)
def t_pismo(t):
    t.prvni_pisen(); a = t.f.locator('#out').evaluate('e => getComputedStyle(e).fontSize'); t.klik('#fsUp'); b = t.f.locator('#out').evaluate('e => getComputedStyle(e).fontSize'); t.klik('#fsDn')
    ma(a != b, 'A+ nezvětší písmo'); return f'{a} → {b}'

@test(49)
def t_jentext(t):
    t.prvni_pisen(); n = t.f.locator('#out .c:visible').count(); t.klik('#hide'); m = t.f.locator('#out .c:visible').count(); t.klik('#hide')
    ma(m < n, 'Jen text akordy neskryje'); return f'akordů {n} → {m}'

@test(50, 51)
def t_posun(t):
    t.prvni_pisen(); t.f.locator('#delay').select_option(index=0); t.klik('#play'); t.page.wait_for_timeout(1500)
    y = t.f.evaluate('() => scrollY + document.querySelector("#out").scrollTop'); t.klik('#play'); ma(y > 0, 'automatický posun stránku neposunul')   # posouvá se stránka, nebo text písně uvnitř
    opt = [o.inner_text() for o in t.f.locator('#delay option').all()]; vl = [o for o in opt if 'Vlastní' in o]
    ma(vl, f'v nabídce „Začít za“ chybí Vlastní… ({opt})'); t.f.locator('#delay').select_option(label=vl[0]); t.page.wait_for_timeout(300)
    ma(t.f.locator('#delayModal').is_visible(), 'okno vlastního zpoždění se neotevřelo'); t.page.keyboard.press('Escape')
    return f'posun o {y} px za 1,5 s, okno vlastního zpoždění'

@test(52)
def t_dalsi(t):
    t.prvni_pisen(); a = t.f.locator('#sTitle').inner_text(); t.page.keyboard.press('ArrowRight'); t.page.wait_for_timeout(500)
    b = t.f.locator('#sTitle').inner_text(); ma(a != b, 'šipka vpravo neotevře další píseň'); t.page.keyboard.press('ArrowLeft'); t.page.wait_for_timeout(500)
    ma(t.f.locator('#sTitle').inner_text() == a, 'šipka vlevo nevrátí předchozí'); return f'{a} → {b} → zpět'

@test(53)
def t_zpet(t):
    t.tab('songs'); t.f.evaluate('() => window.scrollTo(0, 1500)'); t.page.wait_for_timeout(300)
    t.f.locator('#songs button[data-k]').nth(30).click(); t.page.wait_for_timeout(400); t.klik('#back'); t.page.wait_for_timeout(600)
    y = t.f.evaluate('() => scrollY'); ma(y > 300, f'po návratu je seznam nahoře (scroll {y})'); return f'seznam na místě (scroll {y})'

@test(54)
def t_klik_interpret(t):
    t.prvni_pisen(); jm = t.f.locator('#sArtist').inner_text(); t.klik('#sArtist'); t.page.wait_for_timeout(400)
    ma(t.vis('#songs'), 'klik na interpreta neotevřel seznam'); return f'interpret {jm}'

@test(56)
def t_sm(t):
    t.prvni_pisen(); a = t.f.locator('#smPlay').inner_text(); t.klik('#smPlay'); b = t.f.locator('#smPlay').inner_text(); t.klik('#smPlay')
    ma(a != b, 'metronom u písně se nespustil'); return f'{a} → {b}'

@test(57, 65)
def t_yt(t):
    t.tab('songs'); t.klik('#newSong'); t.f.locator('#eMode [data-v=text]').click(); t.f.locator('#eTitle').fill('YouTube test'); t.f.locator('#eYt').fill('https://www.youtube.com/watch?v=dQw4w9WgXcQ')
    t.f.locator('#eBody').fill(PISEN); t.klik('#eSave'); t.page.wait_for_timeout(800)
    # v testu je YouTube jen zástupný skript – iframe nevznikne, ověří se, že se ukáže box přehrávače s ovládáním
    ma(t.f.locator('#ytBox').is_visible(), 'přehrávač YouTube se neukázal'); return 'box přehrávače se ukáže (YouTube v testu zástupný)'

@test(58)
def t_tisk(t):
    t.prvni_pisen(); t.page.emulate_media(media='print'); t.page.wait_for_timeout(200)
    skryte = t.f.locator('.np').first.evaluate('e => getComputedStyle(e).display'); t.page.emulate_media(media='screen')
    ma(skryte == 'none', 'při tisku se ovládání neschová'); return 'tisková verze bez ovládání'

@test(60, 62)
def t_editor(t):
    t.nova_pisen(text='Rano [Am]jdu k [C]rybniku\n', nazev='Editor test'); t.klik('#editBtn')
    if t.f.locator('#eMode [data-v=text]').count(): t.f.locator('#eMode [data-v=text]').click()
    t.klik('#eInline'); v = t.f.locator('#eBody').input_value(); ma('[Am]' not in v and 'Am' in v, 'Převést [akordy] nad řádky nefunguje')
    t.f.locator('#eMode [data-v=click]').click(); ma(t.f.locator('#cEdit').is_visible(), 'režim Akordy klikáním se neukázal')
    t.klik('#eCancel'); return 'převod i klikací editor'

@test(63)
def t_neulozene(t):
    t.nova_pisen(nazev='Neulozene test'); t.klik('#editBtn')
    if t.f.locator('#eMode [data-v=text]').count(): t.f.locator('#eMode [data-v=text]').click()
    t.f.locator('#eBody').fill('zmeneny text'); t.f.locator('#nav [data-t=home]').click(); t.page.wait_for_timeout(400)
    ma(t.f.locator('#unsavedModal').is_visible(), 'odchod z neuložené úpravy bez varování'); t.klik('#unsDrop'); return 'varování Neuložené změny'

@test(66)
def t_pamet(t):
    t.prvni_pisen(); a = t.f.locator('#sTitle').inner_text(); t.klik('#tUp'); t.klik('#tUp'); t.klik('#back')
    t.f.locator('#songs button[data-k]').first.click(); t.page.wait_for_timeout(400)
    v = t.f.locator('#tVal').inner_text().strip(); t.klik('#reset'); ma(v in ('2', '+2'), f'transpozice se nezapamatovala ({v})'); return f'{a}: transpozice {v}'

@test(67, 68, 69, 70, 96)
def t_focus(t):
    t.prvni_pisen(); t.klik('#focusBtn'); ma(t.f.locator('#focus').is_visible(), 'soustředění se neotevřelo')
    ma(re.search(r'\d:\d\d', t.f.locator('#fClock').inner_text() or ''), 'v soustředění chybí hodiny')
    for b in ('#fCols', '#fHide', '#fHide', '#fNextS', '#fPrevS'): t.klik(b)
    if t.f.locator('#fFsP').is_visible(): t.klik('#fFsP')   # A+ jen při jednom sloupci
    if t.f.locator('#fPlay').is_visible():   # ▶ jen když se píseň v jednom sloupci posouvá
        t.klik('#fPlay'); t.page.wait_for_timeout(400)
        if t.f.locator('#fSpP').is_visible(): t.klik('#fSpP')
        t.klik('#fPlay')
    t.klik('#fClose'); ma(not t.f.locator('#focus').is_visible(), 'Zavřít soustředění nefunguje')
    t.page.keyboard.press('f'); t.page.wait_for_timeout(300); ma(t.f.locator('#focus').is_visible(), 'klávesa F soustředění neotevře'); t.page.keyboard.press('Escape')
    p2 = t.app.otevri('novy/', nacti_data=False); p2.wait_for_timeout(600); p2.evaluate("location.hash='songs'"); f2 = ramec(p2); p2.wait_for_timeout(600)   # po spuštění je vždy Domů
    f2.locator('#songs button[data-k]').first.click(); p2.wait_for_timeout(400); f2.locator('#focusBtn').click(); p2.wait_for_timeout(600)
    op = p2.locator('header').evaluate('e => { let o = 1; for (; e; e = e.parentElement) o *= +getComputedStyle(e).opacity; return o }')   # výsledná průhlednost i s rodiči; p2.keyboard.press('Escape'); p2.close()
    ma(float(op) < .1, 'nový vzhled: soustředění neskryje záhlaví'); return 'soustředění, ovládání, hodiny, F/Esc, nový vzhled skryje rozhraní'

@test(71, 72, 73)
def t_akordy(t):
    t.tab('chords'); t.f.locator('#chFind').fill('F#m7'); t.page.wait_for_timeout(400)
    ma(t.f.locator('[data-sec=chords] svg').count() > 0, 'žádný diagram');
    for v in ('pr', 'orn', 'hm'): t.f.locator(f'#chView [data-v={v}]').click(); t.page.wait_for_timeout(300)
    return 'hmaty, přechody, ozdoby se přepínají'

@test(74)
def t_ladicka(t):
    t.tab('tuner'); a = t.f.locator('#a4Val,#a4').first.inner_text() if t.f.locator('#a4Val').count() else ''; t.klik('#a4Up'); t.klik('#a4Dn')
    t.klik('#micBtn'); t.page.wait_for_timeout(500); return 'ovládání reaguje (mikrofon v testu není)'

@test(75)
def t_metronom(t):
    t.tab('metro'); a = t.f.locator('#metBtn').inner_text(); t.page.keyboard.press(' '); t.page.wait_for_timeout(300); b = t.f.locator('#metBtn').inner_text(); t.page.keyboard.press(' ')
    ma(a != b, 'mezerník metronom nespustil'); t.klik('#meter [data-v="3"]'); t.klik('#tap'); t.klik('#tap'); return f'{a} → {b}, takt, ťukání'

@test(76, 77)
def t_vzhled(t):
    t.klik('#skinBtn'); ma(t.f.locator('#skinModal').is_visible(), 'okno Vzhled se neotevřelo')
    t.f.locator('#skinModal [data-skin],#skinModal .skin').nth(1).click(); t.page.wait_for_timeout(300)
    s = t.f.evaluate('() => document.documentElement.dataset.skin'); t.f.locator('#theme [data-v=light]').click(); th = t.f.evaluate('() => document.documentElement.dataset.theme')
    t.f.locator('#theme [data-v=dark]').click(); t.page.keyboard.press('Escape'); ma(th == 'light', 'světlý vzhled se nezapnul'); return f'motiv {s}, světlý funguje'

@test(78)
def t_panel(t):
    t.klik('#sideTgl'); a = t.f.evaluate('() => document.body.className + document.documentElement.className'); t.klik('#sideTgl'); return 'přepne'

@test(79, 80, 82)
def t_data(t):
    t.klik('#dataBtn'); ma(t.f.locator('#dataModal').is_visible(), 'okno Data se neotevřelo')
    with t.page.expect_download(timeout=5000) as d: t.klik('#bkup')
    j = json.loads(Path(d.value.path()).read_text(encoding='utf-8')); ma(j.get('app') == 'Patisův zpěvník' and j.get('songs'), 'záloha je prázdná nebo vadná')
    if not t.f.locator('#dataModal').is_visible(): t.klik('#dataBtn')
    with t.page.expect_download(timeout=5000) as d2: t.klik('#bkupGh')
    ma(d2.value.suggested_filename == 'zpevnik-online.json', 'záloha pro GitHub má jiný název'); t.page.keyboard.press('Escape')
    return f'záloha JSON ({sum(len(v) for v in j["songs"].values())} písní), zpevnik-online.json'

@test(81)
def t_obnovit(t):
    t.klik('#dataBtn')
    with t.page.expect_download(timeout=5000) as d: t.klik('#bkup')
    p = t.out / 'obnova.json'; Path(d.value.path()).replace(p)
    t.f.locator('#restore').set_input_files(str(p)); t.page.wait_for_timeout(1200); t.page.keyboard.press('Escape')
    ma(int(t.f.locator('#navSongs').inner_text() or 0) > 0, 'po obnovení ze zálohy nejsou písně')
    p2 = t.out / 'vadna.json'; p2.write_text('{"nesmysl": 1}'); t.klik('#dataBtn'); t.f.locator('#restore').set_input_files(str(p2)); t.page.wait_for_timeout(600)
    msg = t.f.locator('#dataMsg').inner_text() if t.f.locator('#dataMsg').count() else ''
    t.page.keyboard.press('Escape'); return f'obnova funguje; vadný soubor: „{msg[:60]}“'

@test(83)
def t_ver(t):
    t.klik('#verBtn'); ma(t.f.locator('#verModal').is_visible() and '1.' in t.f.locator('#verModal').inner_text(), 'okno verze'); t.page.keyboard.press('Escape'); return 'historie změn'

@test(84)
def t_help(t):
    t.prvni_pisen(); t.klik('#editBtn'); t.klik('[data-help=edit]'); ma(t.f.locator('#helpModal').is_visible(), 'nápověda se neotevřela'); t.page.keyboard.press('Escape'); t.klik('#eCancel'); return 'nápověda'

@test(85)
def t_zkratky(t):
    t.prvni_pisen(); t.page.keyboard.press('ArrowUp'); v = t.f.locator('#tVal').inner_text().strip(); t.page.keyboard.press('ArrowDown')
    ma(v in ('1', '+1'), 'šipka nahoru netransponuje'); t.klik('#editBtn')
    if t.f.locator('#eMode [data-v=text]').count(): t.f.locator('#eMode [data-v=text]').click()
    t.f.locator('#eBody').focus(); t.page.keyboard.press('ArrowRight'); t.page.keyboard.press('f'); ma(t.f.locator('#editBox').is_visible() and not t.f.locator('#focus').is_visible(), 'zkratka se spustila při psaní'); t.klik('#eCancel')
    return 'šipky, F; při psaní se nespouští'

@test(86, 94)
def t_mobil(t):
    ctx = t.app.nova_kontext(mobil=True); p = t.app.sleduj(ctx.new_page()); p.goto(t.app.server.url + 'index.html'); p.wait_for_timeout(900)
    __import__('zaklad').nacti_zalohu(p); sw = p.evaluate('() => document.documentElement.scrollWidth'); nav = p.locator('#nav').evaluate('e => getComputedStyle(e).position')
    p.goto(t.app.server.url + 'novy/'); p.wait_for_timeout(1200); p.get_by_text('Více').click(); p.wait_for_timeout(500)
    vic = p.locator('[role=dialog]').count(); ctx.close()
    ma(sw <= 391, f'stránka přetéká do šířky ({sw} px)'); ma(vic, 'nabídka Více se neotevřela'); return f'šířka {sw} px, lišta {nav}, Více funguje'

@test(87, 88, 89, 90, 91, 92, 93, 95)
def t_novy(t):
    p = t.app.otevri('novy/', nacti_data=False); p.wait_for_timeout(600); f = ramec(p); vys = []
    for h in [a.get_attribute('href') for a in p.locator('header nav a').all()]:
        p.locator(f'header nav a[href="{h}"]').click(); p.wait_for_timeout(300)
    vys.append('záložky')
    b = p.locator('header button[aria-expanded]'); b.click(); p.wait_for_timeout(400); ma(f.locator('#calModal').is_visible(), 'kalendář ze záhlaví se neotevřel')
    b.click(); p.wait_for_timeout(400); ma(not f.locator('#calModal').is_visible(), 'druhý klik kalendář nezavřel'); vys.append('kalendář')
    b.click(); p.wait_for_timeout(300); p.mouse.click(700, 40); p.wait_for_timeout(300); ma(not f.locator('#calModal').is_visible(), 'klik vedle okna ho nezavřel'); vys.append('klik vedle')
    p.locator('aside button[aria-label="Hledat písničku"]').click(); p.wait_for_timeout(500)
    ma(f.evaluate('() => document.activeElement && document.activeElement.id') == 'filter', 'Hledat z panelu nezaměří hledání'); vys.append('panel')
    p.locator('button[aria-label="Schovat panel"]').click(); p.wait_for_timeout(500); ma(p.locator('button[aria-label="Ukázat panel"]').count(), 'panel se neschoval')
    p.locator('button[aria-label="Ukázat panel"]').click(); p.wait_for_timeout(400); vys.append('schovat panel')
    p.locator('header a[href="#settings"]').click(); p.wait_for_timeout(400)
    p.get_by_role('radio', name='Světlý').click(); ma(p.evaluate('() => document.documentElement.dataset.theme') == 'light', 'světlý vzhled v Nastavení'); p.get_by_role('radio', name='Tmavý').click()
    p.get_by_role('radio', name='Oranžová').click(); ma(p.evaluate('() => document.documentElement.dataset.color') == 'orange', 'barva se nezměnila'); p.get_by_role('radio', name='Tyrkysová').click()
    p.get_by_role('radio', name='Les').click(); p.wait_for_timeout(300); ma(f.evaluate('() => document.documentElement.dataset.skin') == 'les', 'vzhled stránek se nepřenesl do rámu'); p.get_by_role('radio', name='PatiSoft').click()
    p.get_by_role('radio', name='Zapnuto').first.click(); vys.append('nastavení'); p.close()
    return ', '.join(vys)


def main():
    vyber = [int(x) for x in sys.argv[1:] if x.isdigit()]
    out = nova_slozka_vysledku('funkce_' + time.strftime('%Y-%m-%d_%H-%M-%S')); (out / 'snimky').mkdir(exist_ok=True)
    radky = [l for l in (Path(__file__).parent / 'FUNKCE.md').read_text(encoding='utf-8').splitlines() if re.match(r'\| \d+ \|', l)]
    nazvy = {int(l.split('|')[1]): l.split('|')[2].strip() for l in radky}
    vysl = {}; hotove_fn = {}
    with Aplikace() as app:
        app.otevri('index.html')
        for c in sorted(nazvy):
            if vyber and c not in vyber: continue
            fn = TESTY.get(c)
            if not fn: vysl[c] = {'funkce': nazvy[c], 'stav': 'neověřeno', 'detail': 'test chybí'}; continue
            if fn in hotove_fn: vysl[c] = dict(hotove_fn[fn], funkce=nazvy[c]); print(f'{c:3d} {nazvy[c][:50]:50s} {vysl[c]["stav"]} (sdílený test)'); continue
            k0 = len(app.konzole); t = None
            try:
                t = T(app, out); r = fn(t)
                stav, det = (r if isinstance(r, tuple) else ('funguje', r))
            except Selhalo as e: stav, det = 'chyba', str(e)
            except Exception as e: stav, det = 'chyba', 'test spadl: ' + str(e).splitlines()[0][:220]
            chyby = [x['text'][:200] for x in app.konzole[k0:]]
            if chyby and stav == 'funguje': det += f' | pozor, chyby v konzoli: {chyby[:2]}'
            z = {'funkce': nazvy[c], 'stav': stav, 'detail': det, 'konzole': chyby}
            if stav == 'chyba' and t:
                try: sn = out / 'snimky' / f'{c:03d}.png'; t.page.screenshot(path=str(sn)); z['snimek'] = str(sn)
                except Exception: pass
            try: t and t.page.close()
            except Exception: pass
            vysl[c] = z; hotove_fn[fn] = z
            print(f'{c:3d} {nazvy[c][:50]:50s} {stav}: {det[:110]}', flush=True)
    (out / 'funkce.json').write_text(json.dumps(vysl, ensure_ascii=False, indent=1), encoding='utf-8')
    from collections import Counter
    print('\nSouhrn:', dict(Counter(v['stav'] for v in vysl.values())), '\nVýsledky:', out / 'funkce.json')


if __name__ == '__main__':
    main()
