"""Ruční ovladač zpěvníku pro agenty: prochází aplikaci krok za krokem jako člověk.

Každý agent má pod svým jménem vlastní prohlížeč i vlastní kopii dat:
    python tester/ovladac.py @novacek start [--mobil] [--novy] [--prazdne] [--svetly]
    python tester/ovladac.py @novacek snimek [nazev]
    python tester/ovladac.py @novacek prvky                 # očíslovaný seznam viditelných ovládacích prvků
    python tester/ovladac.py @novacek klik 12               # číslo z „prvky“, nebo text:"Uložit", nebo css:#eSave
    python tester/ovladac.py @novacek dvojklik 12
    python tester/ovladac.py @novacek pis 5 "text"          # přepíše pole (číslo / text: / css:), \\n = nový řádek
    python tester/ovladac.py @novacek klavesa Enter         # i kombinace, např. Control+a
    python tester/ovladac.py @novacek otevri novy/#songs    # cesta v kopii aplikace
    python tester/ovladac.py @novacek zpet | vpred | obnov
    python tester/ovladac.py @novacek posun dolu|nahoru|konec|zacatek|<px>
    python tester/ovladac.py @novacek najed 7
    python tester/ovladac.py @novacek zamer                 # kde je klávesové zaměření
    python tester/ovladac.py @novacek velikost 390 844
    python tester/ovladac.py @novacek vzhled tmavy|svetly
    python tester/ovladac.py @novacek text                  # viditelný text stránky
    python tester/ovladac.py @novacek chyby                 # nové chyby konzole / sítě od posledního volání
    python tester/ovladac.py @novacek kontrola              # kontrast, malé písmo, malé plochy, useknutý text…
    python tester/ovladac.py @novacek dotazy ano|ne         # jak odpovídat na dialogy prohlížeče (confirm/alert)
    python tester/ovladac.py @novacek cekej 800
    python tester/ovladac.py @novacek stop
Poznámka: zpěvník maže na dva kliky („Opravdu smazat? Klikni znovu“), ne dialogem prohlížeče.
Snímky a záznam jsou v tester/vysledky/ovladac/<jmeno>/.
"""
import json, os, subprocess, sys, time, urllib.request
from pathlib import Path

ZDE = Path(__file__).resolve().parent
sys.path.insert(0, str(ZDE))
STAV = ZDE / 'vysledky' / 'ovladac'


def stav_soubor(jm): return STAV / f'{jm}.json'


# ───────────────────────── klient ─────────────────────────
def klient(argv):
    if not argv or not argv[0].startswith('@'):
        print(__doc__); sys.exit(2)
    jm, prikaz, args = argv[0][1:], (argv[1] if len(argv) > 1 else 'snimek'), argv[2:]
    STAV.mkdir(parents=True, exist_ok=True)
    sf = stav_soubor(jm)
    if prikaz == 'start':
        if sf.exists():
            try: posli(jm, 'stop', [])
            except Exception: pass
            sf.unlink(missing_ok=True)
        log = open(STAV / f'{jm}.server.log', 'w')
        subprocess.Popen([sys.executable, str(Path(__file__).resolve()), '--server', jm] + args, stdout=log, stderr=log,
                         start_new_session=True, cwd=str(ZDE.parent))
        for _ in range(240):
            if sf.exists():
                try:
                    print(posli(jm, 'uvod', [])); return
                except Exception: pass
            time.sleep(.25)
        print('CHYBA: ovladač se nespustil, viz', STAV / f'{jm}.server.log'); sys.exit(1)
    if not sf.exists():
        print(f'CHYBA: ovladač @{jm} neběží – nejdřív: ovladac.py @{jm} start'); sys.exit(1)
    try:
        print(posli(jm, prikaz, args))
    except Exception as e:
        print('CHYBA spojení s ovladačem:', e); sys.exit(1)
    if prikaz == 'stop': sf.unlink(missing_ok=True)


def posli(jm, prikaz, args):
    port = json.loads(stav_soubor(jm).read_text())['port']
    data = json.dumps({'prikaz': prikaz, 'args': args}).encode()
    r = urllib.request.urlopen(urllib.request.Request(f'http://127.0.0.1:{port}/', data=data), timeout=120)
    return r.read().decode()


# ───────────────────────── server (drží prohlížeč) ─────────────────────────
PRVKY_JS = r"""
() => {
  const sel = 'button,a[href],input,select,textarea,summary,[role=button],[role=tab],[role=radio],[role=switch],[tabindex]:not([tabindex="-1"]),[contenteditable=true]';
  const out = [];
  for (const el of document.querySelectorAll(sel)) {
    const r = el.getBoundingClientRect(), cs = getComputedStyle(el);
    if (r.width < 2 || r.height < 2 || cs.visibility === 'hidden' || cs.display === 'none' || +cs.opacity === 0) continue;
    if (r.bottom < 0 || r.top > innerHeight || r.right < 0 || r.left > innerWidth) continue;
    if (el.closest('[hidden],[inert]')) continue;
    const x = r.left + r.width / 2, y = r.top + r.height / 2, top = document.elementFromPoint(x, y);
    const zakryto = top && top !== el && !el.contains(top) && !top.contains(el);
    let t = (el.getAttribute('aria-label') || el.innerText || el.value || el.placeholder || el.title || '').replace(/\s+/g, ' ').trim();
    out.push({tag: el.tagName.toLowerCase(), typ: el.type || el.getAttribute('role') || '', text: t.slice(0, 70), id: el.id || '',
      x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height), zakryto, vypnuto: !!el.disabled,
      idx: [...document.querySelectorAll(sel)].indexOf(el)});
  }
  return out;
}
"""

ZAMER_JS = r"""
() => { let d = document, el = d.activeElement, cesta = [];
  while (el && el.tagName === 'IFRAME' && el.contentDocument) { cesta.push('iframe'); d = el.contentDocument; el = d.activeElement; }
  if (!el || el === d.body) return 'nic (body)';
  const r = el.getBoundingClientRect();
  return (cesta.length ? '[v rámu] ' : '') + el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + ' „' + (el.getAttribute('aria-label') || el.innerText || el.value || el.placeholder || '').trim().slice(0, 60) + '“ @' + Math.round(r.left) + ',' + Math.round(r.top) + ' ' + Math.round(r.width) + '×' + Math.round(r.height) + ' – viditelný obrys: ' + (getComputedStyle(el).outlineStyle !== 'none' || getComputedStyle(el).boxShadow !== 'none' ? 'ano' : 'ne');
}
"""


def server(jm, opts):
    import http.server
    from zaklad import Aplikace, ramec, VYSLEDKY
    import kontrola
    slozka = VYSLEDKY / 'ovladac' / jm; slozka.mkdir(parents=True, exist_ok=True)
    mobil, novy, prazdne = '--mobil' in opts, '--novy' in opts, '--prazdne' in opts
    app = Aplikace(mobil=mobil, data=not prazdne, vzhled='light' if '--svetly' in opts else None).__enter__()
    s = {'dotazy': 'ano', 'prvky': [], 'n': 0, 'konzole_od': 0, 'sit_od': 0, 'log': open(slozka / 'zaznam.txt', 'a', encoding='utf-8')}
    page = app.otevri('novy/' if novy else 'index.html')

    def na_dialog(d):
        s['log'].write(f'dialog {d.type}: {d.message} -> {s["dotazy"]}\n')
        (d.accept() if s['dotazy'] == 'ano' else d.dismiss())
    page.on('dialog', na_dialog)

    def snimek(nazev=''):
        s['n'] += 1
        p = slozka / f'{s["n"]:03d}{"-" + nazev if nazev else ""}.png'
        page.screenshot(path=str(p)); return str(p)

    def prvky():
        vse = []
        for fi, f in enumerate([page.main_frame] + [f for f in page.frames if f != page.main_frame]):
            try:
                off = {'x': 0, 'y': 0}
                if f != page.main_frame:
                    el = f.frame_element(); b = el.bounding_box() or {'x': 0, 'y': 0}; off = b
                for p in f.evaluate(PRVKY_JS):
                    p['frame'] = fi; p['x'] += round(off['x']); p['y'] += round(off['y']); vse.append(p)
            except Exception: pass
        # z rámu s novým vzhledem vyhodit samotný iframe
        vse = [p for p in vse if p['tag'] != 'iframe']
        s['prvky'] = vse
        return vse

    def frames(): return [page.main_frame] + [f for f in page.frames if f != page.main_frame]

    def najdi(cil):
        """číslo z prvky / text:"…" / css:…  → (locator)"""
        if cil.startswith('text:'):
            t = cil[5:].strip('"')
            for f in frames():
                loc = f.get_by_text(t, exact=False)
                for i in range(loc.count()):
                    if loc.nth(i).is_visible(): return loc.nth(i)
            raise Exception(f'text „{t}“ na obrazovce nevidím')
        if cil.startswith('css:'):
            for f in frames():
                loc = f.locator(cil[4:])
                for i in range(loc.count()):
                    if loc.nth(i).is_visible(): return loc.nth(i)
            raise Exception(f'prvek {cil[4:]} nevidím')
        n = int(cil)
        if not s['prvky']: prvky()
        if n < 1 or n > len(s['prvky']): raise Exception(f'číslo {n} není v seznamu (1–{len(s["prvky"])}), zavolej znovu „prvky“')
        p = s['prvky'][n - 1]
        f = frames()[p['frame']]
        sel = 'button,a[href],input,select,textarea,summary,[role=button],[role=tab],[role=radio],[role=switch],[tabindex]:not([tabindex="-1"]),[contenteditable=true]'
        return f.locator(sel).nth(p['idx'])

    def popis_prvku(p, i):
        z = ' [ZAKRYTO]' if p['zakryto'] else ''
        v = ' [vypnuto]' if p['vypnuto'] else ''
        mal = ' [malé]' if min(p['w'], p['h']) < (40 if mobil else 24) else ''
        return f'{i:3d}. {p["tag"]}{("[" + p["typ"] + "]") if p["typ"] and p["tag"] != "button" else ""} „{p["text"]}“{" #" + p["id"] if p["id"] else ""} @{p["x"]},{p["y"]} {p["w"]}×{p["h"]}{z}{v}{mal}'

    def chyby():
        k = app.konzole[s['konzole_od']:]; n = app.site_chyby[s['sit_od']:]
        s['konzole_od'] = len(app.konzole); s['sit_od'] = len(app.site_chyby)
        stranka = []
        for f in frames():
            try:
                e = f.evaluate('() => { const z = window.__zp; if (!z) return []; const r = z.errors.splice(0); return r; }')
                stranka += e
            except Exception: pass
        hlasky = []
        try:
            t = page.evaluate('() => document.body.innerText')
            for slovo in ('undefined', 'NaN', 'null', '[object', 'Error', 'error', 'selhal', 'Chyba', 'chyba'):
                if slovo in t: hlasky.append(slovo)
        except Exception: pass
        out = []
        for x in k: out.append('konzole: ' + x['text'][:300])
        for x in n: out.append(f'síť: {x["status"]} {x["url"]}')
        for x in stranka: out.append('stránka: ' + x[:300])
        if hlasky: out.append('na obrazovce se objevuje: ' + ', '.join(hlasky) + ' (ověř, jestli jde o chybu)')
        return 'žádné nové chyby' if not out else '\n'.join(out)

    def proved(prikaz, a):
        s['log'].write(f'{time.strftime("%H:%M:%S")} {prikaz} {a}\n'); s['log'].flush()
        if prikaz == 'uvod':
            return f'@{jm} běží ({"mobil 390×844" if mobil else "počítač 1400×860"}, {"nový vzhled" if novy else "původní verze"}, {"prázdná data" if prazdne else "kopie dat ze zálohy"}). Snímek: {snimek("start")}'
        if prikaz == 'snimek': return snimek(a[0] if a else '')
        if prikaz == 'prvky':
            v = prvky(); return '\n'.join(popis_prvku(p, i + 1) for i, p in enumerate(v)) or 'žádné viditelné prvky'
        if prikaz in ('klik', 'dvojklik', 'najed'):
            loc = najdi(a[0])
            if prikaz == 'klik': loc.click(timeout=5000)
            elif prikaz == 'dvojklik': loc.dblclick(timeout=5000)
            else: loc.hover(timeout=5000)
            page.wait_for_timeout(450); s['prvky'] = []
            return f'{prikaz} {a[0]} hotovo. Snímek: {snimek(prikaz)}'
        if prikaz == 'pis':
            loc = najdi(a[0]); text = ' '.join(a[1:]).replace('\\n', '\n')
            tag = loc.evaluate('e => e.tagName')
            if tag in ('INPUT', 'TEXTAREA', 'SELECT'):
                if tag == 'SELECT': loc.select_option(label=text)
                else: loc.fill(text)
            else: loc.click(); page.keyboard.type(text)
            page.wait_for_timeout(300); return f'napsáno ({len(text)} znaků). Snímek: {snimek("pis")}'
        if prikaz == 'klavesa':
            for k in a: page.keyboard.press(k); page.wait_for_timeout(150)
            page.wait_for_timeout(300); s['prvky'] = []; return f'klávesa {" ".join(a)}. Snímek: {snimek("klavesa")}'
        if prikaz == 'otevri':
            page.goto(app.server.url + (a[0] if a else 'index.html').lstrip('/'), wait_until='load'); page.wait_for_timeout(900); s['prvky'] = []
            return f'otevřeno {page.url}. Snímek: {snimek("otevri")}'
        if prikaz in ('zpet', 'vpred', 'obnov'):
            {'zpet': page.go_back, 'vpred': page.go_forward, 'obnov': page.reload}[prikaz](); page.wait_for_timeout(900); s['prvky'] = []
            return f'{prikaz}: {page.url}. Snímek: {snimek(prikaz)}'
        if prikaz == 'posun':
            kam = a[0] if a else 'dolu'
            f = ramec(page)
            if kam in ('konec', 'zacatek'):
                f.evaluate(f'() => window.scrollTo(0, {"document.documentElement.scrollHeight" if kam == "konec" else 0})')
            else:
                dy = {'dolu': 600, 'nahoru': -600}.get(kam)
                dy = dy if dy is not None else int(kam)
                page.mouse.move((page.viewport_size or {'width': 800})['width'] / 2, (page.viewport_size or {'height': 600})['height'] / 2)
                page.mouse.wheel(0, dy)
            page.wait_for_timeout(500); s['prvky'] = []; return f'posunuto ({kam}). Snímek: {snimek("posun")}'
        if prikaz == 'zamer':
            return page.evaluate(ZAMER_JS)
        if prikaz == 'velikost':
            page.set_viewport_size({'width': int(a[0]), 'height': int(a[1])}); page.wait_for_timeout(500); s['prvky'] = []
            return f'velikost {a[0]}×{a[1]}. Snímek: {snimek("velikost")}'
        if prikaz == 'vzhled':
            svetly = a and a[0].startswith('sv')
            page.emulate_media(color_scheme='light' if svetly else 'dark')
            page.evaluate("""s => { try { const L = JSON.parse(localStorage.getItem('zp-look') || '{}'); L.theme = s ? 'light' : 'dark'; localStorage.setItem('zp-look', JSON.stringify(L));
                const k = JSON.parse(localStorage.getItem('kapo-v2') || '{}'); k.theme = s ? 'light' : 'dark'; localStorage.setItem('kapo-v2', JSON.stringify(k)); } catch (e) {} }""", bool(svetly))
            page.reload(); page.wait_for_timeout(1000); s['prvky'] = []
            return f'vzhled {"světlý" if svetly else "tmavý"}. Snímek: {snimek("vzhled")}'
        if prikaz == 'text':
            f = ramec(page)
            t = f.evaluate('() => document.body.innerText')
            hl = page.evaluate('() => document.body.innerText') if f != page.main_frame else ''
            return ((hl[:1500] + '\n──── obsah rámu ────\n') if hl else '') + t[:6000]
        if prikaz == 'chyby': return chyby()
        if prikaz == 'kontrola':
            r = kontrola.zkontroluj(page, mobil=mobil)
            return kontrola.text(r)
        if prikaz == 'dotazy':
            s['dotazy'] = 'ano' if (a and a[0] == 'ano') else 'ne'; return f'na dialogy budu odpovídat: {s["dotazy"]}'
        if prikaz == 'cekej':
            page.wait_for_timeout(int(a[0]) if a else 1000); return f'počkáno. Snímek: {snimek("cekej")}'
        if prikaz == 'stop':
            return 'zastaveno'
        return f'neznámý příkaz „{prikaz}“\n' + __doc__

    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *x): pass
        def do_POST(self):
            d = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
            try: out = proved(d['prikaz'], d.get('args', []))
            except Exception as e:
                try: sn = snimek('chyba')
                except Exception: sn = '?'
                out = f'CHYBA PŘÍKAZU: {str(e).splitlines()[0][:400]}\n(snímek po chybě: {sn}) – ověř na snímku, jestli je chyba v aplikaci, nebo ve tvém kliknutí.'
            self.send_response(200); self.end_headers(); self.wfile.write(out.encode())
            if d['prikaz'] == 'stop': self.server._konec = True

    from zaklad import volny_port
    port = volny_port()
    httpd = http.server.HTTPServer(('127.0.0.1', port), H); httpd._konec = False
    stav_soubor(jm).write_text(json.dumps({'port': port, 'pid': os.getpid()}))
    httpd.timeout = 1
    posledni = time.time()
    while not httpd._konec:
        httpd.handle_request()
        if time.time() - posledni > 3600 * 3: break   # pojistka: po 3 hodinách se ovladač sám ukončí
    try: app.__exit__(None, None, None)
    except Exception: pass
    stav_soubor(jm).unlink(missing_ok=True)


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == '--server':
        server(sys.argv[2], sys.argv[3:])
    else:
        klient(sys.argv[1:])
