"""Kontrola oprav z druhého (důkladného) testu, 25. 12. 2026. Spuštění: python tester/opravy2.py"""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from zaklad import Aplikace, ramec, nacti_zalohu
import re
JS_NOVA = re.search(r'JS_NOVA = """(.*?)"""', (pathlib.Path(__file__).parent / 'opravy.py').read_text(encoding='utf-8'), re.S).group(1)

V = []
def ok(c, nazev, podminka, det=''):
    V.append((c, nazev, bool(podminka), det)); print(f"{c:>3} {'OK ' if podminka else 'CHYBA'} {nazev} {det}", flush=True)
SKRYJ = "() => document.querySelectorAll('.modal:not([hidden])').forEach(m => m.hidden = true)"
DB = "async () => { const m = await new Promise(r => { const q = indexedDB.open('kapo'); q.onsuccess = () => { const tx = q.result.transaction('songs'); const a = tx.objectStore('songs').getAll(); a.onsuccess = () => r(a.result) } }); return JSON.stringify(m) }"

with Aplikace() as app:
    p = app.otevri('index.html'); f = ramec(p)
    # 1 souběžné zápisy
    r = f.evaluate("""async () => { const sel = document.querySelector('#nav [data-t=songs]'); sel.click(); await new Promise(r => setTimeout(r, 300));
      return 'ok' }""")
    f.evaluate(JS_NOVA, ['Soubeh A', 'C\na'])
    # 2 druhé okno: transpozice nevrátí starý text
    p2 = app.otevri('index.html', nacti_data=False); f2 = ramec(p2); p2.wait_for_timeout(500)
    f2.evaluate(SKRYJ); f2.evaluate("() => document.querySelector('#nav [data-t=songs]').click()"); p2.wait_for_timeout(300)
    f2.locator('#filter').fill('Soubeh A'); p2.wait_for_timeout(300); f2.locator('#songs button[data-k]').first.click(); p2.wait_for_timeout(400)
    # okno 1 upraví text
    f.locator('#editBtn').click(); f.locator('#eMode [data-v=text]').click()
    f.evaluate("() => { const b = document.querySelector('#eBody'); b.value = 'C\\nNOVY TEXT'; b.dispatchEvent(new Event('input')) }"); f.locator('#eSave').click(); p.wait_for_timeout(600)
    # okno 2 transponuje a odejde
    f2.locator('#tUp').click(); p2.wait_for_timeout(1300)
    ok(2, 'druhé okno: transpozice nevrátí starý text', 'NOVY TEXT' in f.evaluate(DB))
    # 3 zpěvník z okna 1 přežije uložení zpěvníků v okně 2
    f.evaluate("() => { document.querySelector('#copyBtn').click() }"); p.wait_for_timeout(200)
    f.locator('#copyNew').fill('Zpevnik z okna 1'); f.locator('#copyNew').press('Enter'); p.wait_for_timeout(300); f.evaluate(SKRYJ)
    p2.wait_for_timeout(300); f2.evaluate("() => { document.querySelector('#copyBtn').click() }"); p2.wait_for_timeout(200)
    f2.locator('#copyNew').fill('Zpevnik z okna 2'); f2.locator('#copyNew').press('Enter'); p2.wait_for_timeout(400)
    l = f.evaluate("() => localStorage.getItem('kapo-lists')")
    ok(3, 'zpěvníky z obou oken zůstanou', 'Zpevnik z okna 1' in l and 'Zpevnik z okna 2' in l); p2.close()
    # 1 dva současné zápisy
    r = f.evaluate("""async () => { const st0 = JSON.parse(localStorage.getItem('kapo-books'))[0]; return st0.id }""")
    # 4 logo + píseň na Domů s rozepsanou písní
    f.evaluate(SKRYJ); f.locator('#editBtn').click(); f.locator('#eMode [data-v=text]').click()
    f.evaluate("() => { const b = document.querySelector('#eBody'); b.value = 'rozepsano'; b.dispatchEvent(new Event('input')) }")
    f.evaluate("() => document.querySelector('#brand').click()"); p.wait_for_timeout(300)
    vis = f.locator('#unsavedModal').is_visible()
    if not vis:
        f.evaluate("() => document.querySelector('[data-open]')?.click()"); p.wait_for_timeout(400); vis = f.locator('#unsavedModal').is_visible()
    ok(4, 'logo / píseň na Domů se zeptá na neuložené změny', vis); f.locator('#unsDrop').click(); p.wait_for_timeout(300)
    # 5 7 27 akordy
    out = f.evaluate(JS_NOVA, ['Akord test', 'C Bb F G\ntext\nAno\nHm7/5- C6/9 CSUS4\ntext dva'])
    ok(5, 'Bb se zobrazí jako B', out.split('\n')[0].split()[1] == 'B', out.split('\n')[0])
    f.locator('#tUp').click(); out2 = f.locator('#out').inner_text()
    ok(7, '„Ano“ se netransponuje', 'Ano' in out2)
    ok(27, 'Hm7/5-, C6/9, CSUS4 se transponují', 'Cm7/5-' in out2 and ('C#6/9' in out2 or 'Db6/9' in out2) and ('C#SUS4' in out2 or 'DbSUS4' in out2), out2.split('\n')[3] if len(out2.split('\n')) > 3 else out2)
    f.locator('#tDn').click()
    # 19 {capo:} v editoru hned
    f.evaluate(JS_NOVA, ['Capo test', '{capo: 3}\nC G\ntext'])
    ok(19, '{capo: 3} z editoru platí hned', f.locator('#cVal').inner_text().strip() == '3', f.locator('#cVal').inner_text())
    f.locator('#reset').click()
    # 20 interpret při uložení
    f.evaluate(SKRYJ); f.evaluate("async () => { document.querySelector('#nav [data-t=songs]').click(); await new Promise(r => setTimeout(r, 300)); document.querySelector('#newSong').click() }"); p.wait_for_timeout(300)
    f.locator('#eMode [data-v=text]').click(); f.locator('#eTitle').fill('Jmeno test'); f.locator('#eArtist').fill('Landa Daniel'); f.locator('#eBody').fill('C\na'); f.locator('#eSave').click(); p.wait_for_timeout(700)
    ok(20, '„Landa Daniel“ se při uložení otočí', f.locator('#sArtist').inner_text().strip() == 'Daniel Landa', f.locator('#sArtist').inner_text())
    # 44 otazník v názvu
    f.evaluate(JS_NOVA, ['Kam jdes?', 'C\na']); f.evaluate("() => document.querySelector('#back').click()"); p.wait_for_timeout(300)
    f.locator('#filter').fill('Kam jdes'); p.wait_for_timeout(300)
    ok(44, 'otazník v názvu nezmizí', '？' in f.locator('#songs').inner_text() or '?' in f.locator('#songs').inner_text(), f.locator('#songs button[data-k]').first.inner_text()[:30])
    # 11 koš vrátí píseň do zpěvníku
    f.evaluate(JS_NOVA, ['Kos zpevnik', 'C\na']); f.evaluate("() => document.querySelector('#copyBtn').click()"); p.wait_for_timeout(200)
    f.locator('#copyNew').fill('Kosovy zpevnik'); f.locator('#copyNew').press('Enter'); p.wait_for_timeout(300); f.evaluate(SKRYJ)
    # 12 dvojklik nesmaže
    f.locator('#delBtn').dblclick(); p.wait_for_timeout(400)
    ok(12, 'dvojklik na Smazat nesmaže', f.locator('#songView').is_visible() and f.locator('#sTitle').inner_text() == 'Kos zpevnik')
    p.wait_for_timeout(600); f.locator('#delBtn').click(); p.wait_for_timeout(600)
    f.evaluate("() => { document.querySelector('#nav [data-t=songs]').click() }"); p.wait_for_timeout(300); f.locator('#trashBtn').click(); p.wait_for_timeout(200)
    f.locator('#trashList button').first.click(); p.wait_for_timeout(600)
    l = json.loads(f.evaluate("() => localStorage.getItem('kapo-lists')")); kz = [x for x in l if x['name'] == 'Kosovy zpevnik'][0]
    ok(11, 'obnova z koše vrátí píseň i do zpěvníku', any('Kos zpevnik' in k for k in kz['items']), f.locator('#trashMsg').inner_text()[:90])
    f.evaluate(SKRYJ)
    # 14 poškozená záloha
    n0 = f.evaluate("() => JSON.parse(localStorage.getItem('kapo-books')).reduce((s,b)=>s+(b.songs||[]).length,0)")
    bad = pathlib.Path('/tmp/vadna.json'); bad.write_text(json.dumps({'app': 'Patisův zpěvník', 'books': [{'id': 'x', 'name': 'a', 'kind': 'local'}], 'songs': {'x': None}}), encoding='utf-8')
    f.evaluate("() => document.querySelector('#dataBtn, [data-open=data], #dataOpen')?.click()"); 
    f.locator('#restore').set_input_files(str(bad)); p.wait_for_timeout(500)
    n1 = f.evaluate("() => JSON.parse(localStorage.getItem('kapo-books')).reduce((s,b)=>s+(b.songs||[]).length,0)")
    ok(14, 'poškozená záloha nic nezmění', n0 == n1 and 'poškozená' in f.locator('#dataMsg').inner_text(), f.locator('#dataMsg').inner_text()[:80])
    # 47 metronom
    f.evaluate(SKRYJ); f.evaluate("() => document.querySelector('#nav [data-t=metro]').click()"); p.wait_for_timeout(300); f.locator('#metBtn').click()
    f.evaluate("() => document.querySelector('#nav [data-t=home]').click()"); p.wait_for_timeout(300)
    ok(47, 'běžící metronom je vidět i jinde', f.locator('#metPill').is_visible()); f.locator('#metPill').click(); p.wait_for_timeout(200)
    ok(47, 'odznak metronom zastaví', not f.locator('#metPill').is_visible())

    # nový vzhled: rychlé klikání na Verzi v Nastavení, gesto Zpět
    pn = app.otevri('novy/', nacti_data=False); pn.wait_for_timeout(700); pn.evaluate("location.hash='settings'"); pn.wait_for_timeout(500)
    pn.evaluate("""()=>{window._bad=0;const fr=document.querySelector('iframe');const loop=()=>{const m=fr.closest('main');const vis=!m.className.includes('invisible');
      const d=fr.contentDocument;if(vis&&!d.documentElement.classList.contains('peek'))window._bad++;requestAnimationFrame(loop)};loop()}""")
    b = pn.locator('aside [aria-label^="Verze"]').first
    for i in range(8): b.click(); pn.wait_for_timeout(40)
    pn.wait_for_timeout(600)
    ok(17, 'rychlé klikání na Verzi neproblikne stránkou', pn.evaluate('_bad') == 0, f'{pn.evaluate("_bad")} snímků')
    fn = ramec(pn); fn.evaluate(SKRYJ)
    pn.evaluate("location.hash='songs'"); pn.wait_for_timeout(700); fn.locator('#songs button[data-k]').first.click(); pn.wait_for_timeout(500)
    pn.go_back(); pn.wait_for_timeout(600)
    ok(37, 'gesto Zpět z písně vrátí na seznam', fn.locator('#listView').is_visible() and pn.evaluate('location.hash') == '#songs', pn.evaluate('location.hash'))
    # 39 Tab neuteče z okna
    b.click(); pn.wait_for_timeout(500)
    for i in range(12): pn.keyboard.press('Tab')
    ok(39, 'Tab zůstane v okně', pn.evaluate("document.activeElement.tagName") == 'IFRAME', pn.evaluate("document.activeElement.tagName"))
    pn.keyboard.press('Escape'); pn.wait_for_timeout(400)

    # telefon: soustředění
    m = app.context.browser.new_context(viewport={'width': 360, 'height': 740}, is_mobile=True, has_touch=True)
    pm = m.new_page(); pm.goto(app.server.url + 'index.html'); pm.wait_for_timeout(900); nacti_zalohu(pm); pm.wait_for_timeout(400); fm = ramec(pm)
    fm.evaluate(SKRYJ); fm.evaluate("async()=>{document.querySelector('#nav [data-t=songs]').click();await new Promise(r=>setTimeout(r,300));document.querySelector('#filter').value='Bílý den';document.querySelector('#filter').dispatchEvent(new Event('input'));await new Promise(r=>setTimeout(r,300));document.querySelector('#songs button[data-k]').click()}"); pm.wait_for_timeout(500)
    ok(35, 'telefon: plovoucí ▶ u písně', fm.locator('#fabPlay').is_visible())
    fm.evaluate("()=>document.querySelector('#focusBtn').click()"); pm.wait_for_timeout(900)
    g = fm.evaluate("()=>{const p=document.querySelector('#fPage').getBoundingClientRect(),n=document.querySelector('.fnav').getBoundingClientRect(),b=document.querySelector('.fbar').getBoundingClientRect();return [Math.round(p.bottom),Math.round(n.top),Math.round(b.height),innerHeight,document.querySelector('#fPage').scrollWidth,document.querySelector('#fPage').clientWidth]}")
    ok(8, 'telefon: šipky soustředění nejsou přes text', g[1] >= g[0] - 1, str(g))
    ok(10, 'telefon: lišta soustředění malá', g[2] <= 0.2 * g[3], f'{g[2]} z {g[3]} px')
    ok(9, 'telefon 360: nic nepřetéká do strany (C/H celý)', g[4] <= g[5] + 1, str(g[4:]))
    m.close()

(pathlib.Path(__file__).parent / 'vysledky' / 'opravy2.json').write_text(json.dumps(V, ensure_ascii=False, indent=1), encoding='utf-8')
print('\nOK', sum(1 for x in V if x[2]), 'z', len(V))
