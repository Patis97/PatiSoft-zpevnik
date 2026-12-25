"""Průzkumník, zlobivý uživatel a galerie.

    python tester/pruzkum.py             # vše (průzkumník + zlobil + galerie)
    python tester/pruzkum.py pruzkumnik | zlobil | galerie

Průzkumník: na každé obrazovce klikne na každé viditelné tlačítko a zapíše, co se stalo
            („chyba“, „žádná viditelná reakce“, „otevřelo okno“, „změnila se obrazovka“, „změna obsahu“).
Zlobivý uživatel: 160 náhodných akcí (dvojkliky, nesmysly do polí, Zpět/Vpřed, obnovení, rychlé přepínání, změna velikosti okna).
Galerie: snímky všech obrazovek v tmavém, světlém a mobilním zobrazení (původní verze i nový vzhled).
"""
import io, json, random, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from zaklad import Aplikace, ramec, nova_slozka_vysledku, nacti_zalohu

STAV_JS = """() => { const m = [...document.querySelectorAll('.modal')].filter(x => !x.hidden).map(x => x.id);
  const v = [...document.querySelectorAll('section.pane')].filter(x => !x.hidden).map(x => x.dataset.sec);
  return {t: document.body.innerText.length, h: document.body.innerText.slice(0, 4000), m, v, sv: !document.querySelector('#songView')?.hidden,
          f: !document.querySelector('#focus')?.hidden, url: location.href}; }"""


def _tlacitka(f):
    return f.evaluate("""() => [...document.querySelectorAll('button,[role=button],summary,a[href]')].map((e, i) => {
      const r = e.getBoundingClientRect(), cs = getComputedStyle(e);
      const vis = r.width > 2 && r.height > 2 && cs.visibility !== 'hidden' && cs.display !== 'none' && !e.closest('[hidden],[inert]') && !e.disabled;
      return vis ? {i, t: (e.getAttribute('aria-label') || e.innerText || e.title || '').replace(/\\s+/g, ' ').trim().slice(0, 60), id: e.id} : null; }).filter(Boolean)""")


def pruzkumnik(app, out, h=None):
    vysl = []
    p = app.otevri('index.html', nacti_data=False)
    f = ramec(p)
    tabs = [b.get_attribute('data-t') for b in f.locator('#nav [data-t]').all()]
    obrazovky = [('home', None), ('songs', None), ('song', 'píseň'), ('books', None), ('chords', None), ('tuner', None), ('metro', None)]
    for scr, _ in obrazovky:
        if scr != 'song' and scr not in tabs: continue
        def jdi():
            f.evaluate("() => document.querySelectorAll('.modal:not([hidden])').forEach(m => m.hidden = true)")
            if f.locator('#focus').is_visible(): p.keyboard.press('Escape'); p.wait_for_timeout(300)
            if f.locator('#editBox').is_visible() and f.locator('#eCancel').is_visible(): f.locator('#eCancel').click(); p.wait_for_timeout(200)
            if f.locator('#unsavedModal').is_visible(): f.locator('#unsDrop').click(); p.wait_for_timeout(200)
            if scr == 'song':
                f.locator('#nav [data-t=songs]').evaluate('e => e.click()'); p.wait_for_timeout(300)
                f.locator('#songs button[data-k]').first.click(); p.wait_for_timeout(500)
            else:
                f.locator(f'#nav [data-t={scr}]').evaluate('e => e.click()'); p.wait_for_timeout(400)
        jdi()
        seznam = _tlacitka(f)
        print(f'průzkumník: {scr} – {len(seznam)} tlačítek', flush=True)
        for b in seznam:
            if h: h.nastav(f'průzkumník {scr}: {b["t"] or b["id"]}')
            if b['id'] in ('restore',) or b['t'].startswith('Stáhnout') or 'Tisk' == b['t']: continue
            jdi()
            k0 = len(app.konzole)
            pred = f.evaluate(STAV_JS); img0 = p.screenshot()
            try:
                loc = f.locator('button,[role=button],summary,a[href]').nth(b['i'])
                if not loc.is_visible(): continue
                with p.expect_download(timeout=700) as dl_info:
                    loc.click(timeout=2500, no_wait_after=True)
                vysledek = 'stáhl se soubor'
            except Exception as e:
                msg = str(e)
                if 'Timeout' in msg and 'download' in msg.lower(): vysledek = None
                elif 'expect_download' in msg or 'waiting for event "download"' in msg: vysledek = None
                else: vysledek = None if 'download' in msg else 'nejde kliknout: ' + msg.splitlines()[0][:120]
            p.wait_for_timeout(500)
            if vysledek is None:
                po = f.evaluate(STAV_JS); img1 = p.screenshot()
                if len(app.konzole) > k0: vysledek = 'chyba: ' + app.konzole[-1]['text'][:160]
                elif po['m'] != pred['m'] and po['m']: vysledek = 'otevřelo okno ' + ','.join(po['m'])
                elif po['v'] != pred['v'] or po['sv'] != pred['sv'] or po['f'] != pred['f'] or po['url'] != pred['url']: vysledek = 'změnila se obrazovka'
                elif po['h'] != pred['h'] or img0 != img1: vysledek = 'změna obsahu'
                else: vysledek = 'žádná viditelná reakce'
            vysl.append({'obrazovka': scr, 'tlacitko': b['t'] or b['id'] or '(bez popisku)', 'id': b['id'], 'vysledek': vysledek})
    p.close()
    (out / 'pruzkumnik.json').write_text(json.dumps(vysl, ensure_ascii=False, indent=1), encoding='utf-8')
    from collections import Counter
    print('průzkumník:', dict(Counter(v['vysledek'].split(':')[0].split(' ')[0] for v in vysl)), flush=True)
    return vysl


NESMYSLY = ['', '   ', 'x' * 5000, '<b>tučně</b>', '<img src=x onerror=alert(1)>', '"\'`', 'ěščřžýáíéůú', '😀🎸', '[Xyz]', '[Am', '[]', '-1', '99999', '\n\n\n']


def zlobil(app, out, h=None, n=160, seed=7):
    rnd = random.Random(seed); log = []
    p = app.otevri('index.html', nacti_data=False)
    p.on('dialog', lambda d: d.dismiss())
    for i in range(n):
        if h: h.nastav(f'zlobil akce {i}')
        if not p.url.startswith(app.server.url):   # Zpět mimo aplikaci (about:blank) – vrátit se do aplikace
            p.goto(app.server.url + 'index.html'); p.wait_for_timeout(700)
        f = ramec(p); akce = rnd.choice(['klik', 'klik', 'klik', 'dvojklik', 'pis', 'zpet', 'vpred', 'obnov', 'prepni', 'velikost', 'klavesa', 'posun'])
        k0 = len(app.konzole); popis = akce
        try:
            if akce in ('klik', 'dvojklik'):
                b = _tlacitka(f)
                b = [x for x in b if x['id'] not in ('restore', 'cfRemove')]
                if b:
                    x = rnd.choice(b); popis += f' „{x["t"] or x["id"]}“'
                    loc = f.locator('button,[role=button],summary,a[href]').nth(x['i'])
                    (loc.dblclick if akce == 'dvojklik' else loc.click)(timeout=1500, no_wait_after=True)
            elif akce == 'pis':
                pole = f.locator('input:visible:not([type=file]):not([type=range]):not([type=checkbox]),textarea:visible')
                if pole.count():
                    x = pole.nth(rnd.randrange(pole.count())); t = rnd.choice(NESMYSLY); popis += f' {len(t)} znaků „{t[:20]}“'
                    x.fill(t, timeout=1500); x.press('Enter')
            elif akce == 'zpet':
                p.go_back(timeout=3000)
                if not p.url.startswith(app.server.url): popis += ' (mimo aplikaci, návrat)'
            elif akce == 'vpred': p.go_forward(timeout=3000)
            elif akce == 'obnov': p.reload(); p.wait_for_timeout(700)
            elif akce == 'prepni':
                tabs = f.locator('#nav [data-t]')
                for _ in range(5): tabs.nth(rnd.randrange(tabs.count())).evaluate('e => e.click()'); p.wait_for_timeout(40)
            elif akce == 'velikost':
                w, hh = rnd.choice([(390, 844), (844, 390), (360, 640), (768, 1024), (1400, 860), (1024, 700)]); popis += f' {w}×{hh}'
                p.set_viewport_size({'width': w, 'height': hh})
            elif akce == 'klavesa':
                k = rnd.choice(['Escape', 'Enter', 'ArrowRight', 'ArrowLeft', 'ArrowUp', 'ArrowDown', ' ', 'f', '+', '-', 'Tab']); popis += ' ' + repr(k); p.keyboard.press(k)
            elif akce == 'posun': p.mouse.wheel(0, rnd.choice([-900, -300, 300, 900, 3000]))
            p.wait_for_timeout(120)
            stav = 'ok'
        except Exception as e:
            stav = 'nešlo: ' + str(e).splitlines()[0][:100]
        chyby = [x['text'][:200] for x in app.konzole[k0:]]
        try:
            t = ramec(p).evaluate('() => document.body.innerText')
            if len(t.strip()) < 20: chyby.append('prázdná obrazovka')
            for s in ('undefined', 'NaN', '[object Object]'):
                if s in t: chyby.append(f'na obrazovce „{s}“')
        except Exception: pass
        zaznam = {'akce': i, 'co': popis, 'stav': stav, 'chyby': chyby}
        if chyby:
            sn = out / 'snimky' / f'zlobil-{i:03d}.png'; sn.parent.mkdir(exist_ok=True)
            try: p.screenshot(path=str(sn)); zaznam['snimek'] = str(sn.relative_to(out))
            except Exception: pass
        log.append(zaznam)
    # jde aplikace dál používat?
    try:
        p.set_viewport_size({'width': 1400, 'height': 860}); f = ramec(p)
        f.locator('#nav [data-t=songs]').evaluate('e => e.click()'); p.wait_for_timeout(400)
        ok = f.locator('#songs button[data-k]').count() > 0
    except Exception: ok = False
    p.close()
    vysl = {'akci': n, 'seed': seed, 's_chybou': sum(1 for x in log if x['chyby']), 'aplikace_jde_dal': ok, 'zaznam': log}
    (out / 'zlobil.json').write_text(json.dumps(vysl, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'zlobil: {vysl["s_chybou"]} akcí s chybou, aplikace jde dál: {ok}', flush=True)
    return {k: v for k, v in vysl.items() if k != 'zaznam'} | {'chyby': [x for x in log if x['chyby']][:40]}


def galerie(app, out, h=None):
    g = out / 'galerie'; g.mkdir(exist_ok=True); seznam = []
    for rezim in ('tmavy', 'svetly', 'mobil'):
        ctx = app.nova_kontext(mobil=(rezim == 'mobil'))
        if rezim == 'svetly':
            ctx.add_init_script("try{const L=JSON.parse(localStorage.getItem('zp-look')||'{}');L.theme='light';localStorage.setItem('zp-look',JSON.stringify(L))}catch(e){}")
        p = app.sleduj(ctx.new_page()); p.goto(app.server.url + 'index.html'); p.wait_for_timeout(800); nacti_zalohu(p)
        f = ramec(p)
        if rezim == 'svetly':   # světlý vzhled přes okno Vzhled (jako uživatel)
            try:
                f.locator('#skinBtn').click(); p.wait_for_timeout(300); f.locator('#theme [data-v=light]').click(); p.wait_for_timeout(300); p.keyboard.press('Escape')
            except Exception: pass
        for verze in ('index.html', 'novy/'):
            if verze == 'novy/': p.goto(app.server.url + 'novy/'); p.wait_for_timeout(1300); f = ramec(p)
            tabs = [b.get_attribute('data-t') for b in f.locator('#nav [data-t]').all()]
            for t in tabs + ['song']:
                if h: h.nastav(f'galerie {rezim} {verze} {t}')
                try:
                    if t == 'song':
                        f.locator('#nav [data-t=songs]').evaluate('e => e.click()'); p.wait_for_timeout(400)
                        f.locator('#songs button[data-k]').first.click(); p.wait_for_timeout(700)
                    else:
                        f.locator(f'#nav [data-t={t}]').evaluate('e => e.click()'); p.wait_for_timeout(700)
                    jm = f'{rezim}-{"novy" if verze == "novy/" else "puvodni"}-{t}.png'
                    p.screenshot(path=str(g / jm)); seznam.append('galerie/' + jm)
                except Exception as e:
                    seznam.append(f'CHYBA {rezim} {verze} {t}: {str(e)[:100]}')
            if verze == 'novy/':
                try:
                    p.locator('header a[href="#settings"]').click(); p.wait_for_timeout(700)
                    jm = f'{rezim}-novy-nastaveni.png'; p.screenshot(path=str(g / jm)); seznam.append('galerie/' + jm)
                except Exception: pass
        ctx.close()
    print(f'galerie: {len(seznam)} snímků', flush=True)
    return seznam


if __name__ == '__main__':
    co = sys.argv[1] if len(sys.argv) > 1 else 'vse'
    out = nova_slozka_vysledku('pruzkum_' + time.strftime('%Y-%m-%d_%H-%M-%S'))
    (out / 'snimky').mkdir(exist_ok=True)
    with Aplikace() as app:
        app.otevri('index.html')
        r = {}
        if co in ('vse', 'pruzkumnik'): r['pruzkum'] = pruzkumnik(app, out)
        if co in ('vse', 'zlobil'): r['zlobil'] = zlobil(app, out)
        if co in ('vse', 'galerie'): r['galerie'] = galerie(app, out)
    (out / 'pruzkum.json').write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding='utf-8')
    print('Výsledky:', out)
