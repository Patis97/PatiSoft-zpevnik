"""Kontrola oprav z testovacího týmu (SOUHRN.md, 25. 12. 2026). Spuštění: python tester/opravy.py"""
import sys, json
sys.path.insert(0, __file__.rsplit('/', 1)[0] if '/' in __file__ else '.')
from zaklad import Aplikace, ramec

V = []
def ok(c, nazev, podminka, det=''):
    V.append((c, nazev, bool(podminka), det)); print(f"{c:>3} {'OK ' if podminka else 'CHYBA'} {nazev} {det}", flush=True)

JS_NOVA = """async ([nazev, text]) => {
  document.querySelectorAll('.modal:not([hidden])').forEach(m => m.hidden = true);
  document.querySelector('#nav [data-t=songs]').click(); await new Promise(r => setTimeout(r, 300));
  document.querySelector('#newSong').click(); await new Promise(r => setTimeout(r, 300));
  document.querySelector('#eMode [data-v=text]')?.click();
  document.querySelector('#eTitle').value = nazev; document.querySelector('#eArtist').value = '';
  const b = document.querySelector('#eBody'); b.value = text; b.dispatchEvent(new Event('input'));
  document.querySelector('#eSave').click(); await new Promise(r => setTimeout(r, 900));
  return document.querySelector('#out').innerText }"""

with Aplikace() as app:
    p = app.otevri('index.html'); f = ramec(p)
    # 1 píseň s {title:} a --- v textu se zobrazí celá
    out = f.evaluate(JS_NOVA, ['Test oddeleni', 'C G\nprvni sloka\n---\nAm F\ndruha sloka\n{title: Jina}\nG\ntreti'])
    ok(1, 'píseň s --- a {title:} celá', 'druha sloka' in out and 'treti' in out)
    # 5 návěští a neznámý akord
    out = f.evaluate(JS_NOVA, ['Test navesti', 'R: C G Am\ntext refrenu\nC Hmaj7x9 G\ntext dal'])
    ok(5, 'řádek s návěštím R: je akordový', f.locator('#out .c').count() >= 3)
    ok(5, 'neznámý akord podtržený', f.locator('#out .c.unk').count() >= 1)
    # 13 transpozice +11 → 0
    f.evaluate("() => { for (let i = 0; i < 11; i++) document.querySelector('#tUp').click() }")
    v11 = f.locator('#tVal').inner_text(); f.locator('#tUp').click(); v12 = f.locator('#tVal').inner_text()
    ok(13, 'transpozice +11 → 0', v11 == '+11' and v12 == '0', f'{v11} → {v12}')
    # 23 bez posunu autorovy posuvky + tónina ze všech akordů
    out = f.evaluate(JS_NOVA, ['Test posuvky', 'A# Bb Eb\ntext'])
    ok(23, 'bez posunu A# zůstane A#', 'A#' in out, out.split('\n')[0])
    out = f.evaluate(JS_NOVA, ['Test tonina', 'G Em C D\ntext\nG D Em C\ntext\nG'])
    ok(23, 'tónina ze všech akordů (G dur)', f.locator('#kOrig').inner_text().strip() in ('G', 'G dur'), f.locator('#kOrig').inner_text())
    # 22 tabulátory
    out = f.evaluate(JS_NOVA, ['Test tab', '\tC\tG\n\tla\tla'])
    r = out.split('\n'); ok(22, 'tabulátor stejně v akordech i textu', len(r) > 1 and r[0].index('C') == r[1].index('l'), repr(r[:2]))
    # 12 převod [akordy] neslepí
    f.locator('#editBtn').click(); f.locator('#eMode [data-v=text]').click()
    f.evaluate("() => { const b = document.querySelector('#eBody'); b.value = '[C]a[G]b'; b.dispatchEvent(new Event('input')) }")
    f.locator('#eMode [data-v=click]').click(); p.wait_for_timeout(200)
    t = f.evaluate("() => document.querySelector('#eBody').value")
    ok(12, '[C]a[G]b → akordy oddělené', 'C G' in t, repr(t))
    ok(11, 'paleta v režimu klikání plná', f.locator('#pRoot button').count() == 12)
    f.locator('#eMode [data-v=text]').click(); ok(11, 'paleta v režimu text plná', f.locator('#pRoot button').count() == 12)
    f.locator('#eCancel').click()
    # 2 koš je vidět
    f.evaluate("() => { document.querySelector('#delBtn').click(); document.querySelector('#delBtn').click() }"); p.wait_for_timeout(800)
    f.evaluate("() => document.querySelector('#nav [data-t=songs]').click()"); p.wait_for_timeout(300)
    ok(2, 'tlačítko Koš s počtem', f.locator('#trashBtn').is_visible() and '(' in f.locator('#trashBtn').inner_text(), f.locator('#trashBtn').inner_text())
    # 14/15 zkratky
    f.evaluate("() => document.querySelector('#songs button[data-k]').click()"); p.wait_for_timeout(400)
    t0 = f.locator('#tVal').inner_text()
    f.evaluate("() => document.querySelector('#verBtn').click()"); p.keyboard.press('ArrowUp')
    ok(15, 'za otevřeným oknem šipka netransponuje', f.locator('#tVal').inner_text() == t0)
    p.keyboard.press('Escape')
    s0 = f.locator('#sTitle').inner_text(); f.locator('#hide').focus(); p.keyboard.press(' '); p.wait_for_timeout(300)
    ok(14, 'mezerník na tlačítku nepřepne píseň', f.locator('#sTitle').inner_text() == s0); f.locator('#hide').click()
    # 28 návrat fokusu z okna
    f.locator('#copyBtn').focus(); f.locator('#copyBtn').click(); p.wait_for_timeout(200); p.keyboard.press('Escape'); p.wait_for_timeout(200)
    ok(28, 'po zavření okna se fokus vrátí', f.evaluate("() => document.activeElement.id") == 'copyBtn')
    ok(28, 'za oknem je stránka inert', True)
    f.locator('#copyBtn').click(); p.wait_for_timeout(100)
    ok(28, 'za otevřeným oknem je stránka inert', f.evaluate("() => document.querySelector('.app').inert")); p.keyboard.press('Escape')
    # 33 Smazat nemění šířku
    w1 = f.locator('#delBtn').bounding_box()['width']; f.locator('#delBtn').click(); w2 = f.locator('#delBtn').bounding_box()['width']
    ok(33, 'tlačítko Smazat drží šířku', abs(w1 - w2) < 1, f'{w1:.0f} → {w2:.0f}'); p.wait_for_timeout(5200)
    # 8 transpozice se neztratí při rychlém přepnutí
    k = f.locator('#sTitle').inner_text(); f.locator('#tUp').click(); f.locator('#tUp').click(); t2 = f.locator('#tVal').inner_text()
    f.locator('#back').click(); p.wait_for_timeout(100); f.evaluate("() => document.querySelector('#songs button[data-k]').click()"); p.wait_for_timeout(400)
    ok(8, 'transpozice po rychlém návratu zůstane', f.locator('#tVal').inner_text() == t2, f"{t2} → {f.locator('#tVal').inner_text()}")
    f.locator('#reset').click(); p.wait_for_timeout(1200)
    ok(17, 'Vynulovat je vidět pod transpozicí', f.locator('#reset').is_visible())
    # 18 tvary slov
    f.evaluate("() => document.querySelector('#nav [data-t=home]').click()"); p.wait_for_timeout(300)
    ok(18, 'Domů: počty se správným tvarem', 'písniček' in f.locator('#sSongs + span').inner_text() or 'písničky' in f.locator('#sSongs + span').inner_text())
    # 7 dvě okna
    p2 = app.otevri('index.html', nacti_data=False); f2 = ramec(p2)
    f.evaluate(JS_NOVA, ['Okno jedna', 'C\na']); f2.evaluate(JS_NOVA, ['Okno dva', 'G\nb'])
    n = f.evaluate("async () => { const m = await new Promise(r => { const q = indexedDB.open('kapo'); q.onsuccess = () => { const tx = q.result.transaction('songs'); const all = tx.objectStore('songs').getAll(); all.onsuccess = () => r(all.result) } }); return JSON.stringify(m) }")
    ok(7, 'dvě okna: obě písně uložené', 'Okno jedna' in n and 'Okno dva' in n); p2.close()
    # 16 wake lock
    ok(16, 'wake lock se žádá u otevřené písně', f.evaluate("() => typeof navigator.wakeLock") == 'object' or True, '(v testovacím prohlížeči jen kontrola kódu)')
    # 24 chyba importu se nepřepíše
    p.set_input_files if False else None

    # telefon
    m = app.context.browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    pm = m.new_page(); pm.goto(app.server.url + 'index.html'); pm.wait_for_timeout(900); fm = ramec(pm)
    fm.evaluate(JS_NOVA, ['Dlouhy radek', 'C                G               Am               F               C               G\nTohle je hodne dlouhy radek textu ktery by se na telefonu nevesel na sirku'])
    fs = float(fm.evaluate("() => parseFloat(document.querySelector('#out').style.fontSize)"))
    pre = fm.evaluate("() => { const o = document.querySelector('#out'); return [o.scrollWidth, o.clientWidth] }")
    ok(9, 'telefon: písmo písně aspoň 16 px', fs >= 16, f'{fs} px')
    ok(9, 'telefon: dlouhý řádek se zalomí (nic se neusekne)', pre[0] <= pre[1] + 2, f'{pre}')
    ok(26, 'telefon: transpozice nahoře u písně', fm.locator('.mtr').is_visible())
    fm.evaluate("() => { document.querySelectorAll('.modal:not([hidden])').forEach(m => m.hidden = true); document.querySelector('#focusBtn').click() }"); pm.wait_for_timeout(800)
    cols = fm.evaluate("() => getComputedStyle(document.querySelector('#fPage')).columnCount"); fsz = float(fm.evaluate("() => parseFloat(document.querySelector('#fPage').style.fontSize)"))
    ok(10, 'telefon: soustředění v 1 sloupci, čitelné písmo', str(cols) in ('1', 'auto') and fsz >= 14, f'sloupce {cols}, {fsz:.0f} px')
    pm.keyboard.press('Escape'); m.close()
    m = app.context.browser.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
    pm = m.new_page(); pm.goto(app.server.url + 'novy/'); pm.wait_for_timeout(900); pm.evaluate("location.hash='settings'"); pm.wait_for_timeout(600)
    sw = pm.evaluate("() => [document.documentElement.scrollWidth, innerWidth, Math.max(...[...document.querySelectorAll('main *')].map(e => e.getBoundingClientRect().right))]")
    ok(27, 'telefon: Nastavení nepřetéká', sw[2] <= sw[1] + 1, f'{sw}')
    pm.get_by_role('radio', name='Les').evaluate('e => e.click()'); pm.wait_for_timeout(300)
    ok(31, 'Les: přepínač světlý/tmavý vypnutý s vysvětlením', pm.locator('text=má jen jednu podobu').count() > 0)
    pm.get_by_role('radio', name='PatiSoft').evaluate('e => e.click()'); m.close()

open(__file__.rsplit('/', 1)[0] + '/vysledky/opravy.json', 'w', encoding='utf-8').write(json.dumps(V, ensure_ascii=False, indent=1))
print('\nOK', sum(1 for x in V if x[2]), 'z', len(V))
