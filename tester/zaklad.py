"""Základ testů zpěvníku: kopie aplikace + kopie dat, volný port, neviditelný prohlížeč, zástupný internet.

Skutečná data se nikdy nemění:
  * aplikace se zkopíruje do dočasné složky a obsluhuje se odtud (vlastní server na volném portu),
  * prohlížeč má vždy čistý profil (data zpěvníku jsou v prohlížeči), naplní se kopií zálohy
    zpevnik-online.json (stejně jako tlačítko „Načíst zálohu“),
  * všechny požadavky mimo 127.0.0.1 dostanou zástupnou odpověď (počasí, Wikipedie, YouTube, písma…).

Použití:
    from zaklad import Aplikace
    with Aplikace(mobil=False) as app:
        page = app.otevri()          # stará verze (index.html), data načtená
        page2 = app.otevri('novy/')  # nový vzhled
"""
import json, os, shutil, socket, tempfile, threading, time, http.server, functools
from pathlib import Path

PROJEKT = Path(__file__).resolve().parent.parent
VYSLEDKY = Path(__file__).resolve().parent / 'vysledky'
KOPIROVAT = ['index.html', 'sw.js', 'uvod.js', 'manifest.webmanifest', 'favicon.ico', 'icon.svg', 'icon-192.png',
             'icon-512.png', 'icon-maskable.png', 'apple-touch-icon.png', 'zpevnik-online.json', 'novy', 'fonts']
MOBIL = dict(viewport={'width': 390, 'height': 844}, device_scale_factor=3, is_mobile=True, has_touch=True,
             user_agent='Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1')
POCITAC = dict(viewport={'width': 1400, 'height': 860})

# Zástupné odpovědi internetových služeb (aplikace s nimi musí umět žít i offline).
POCASI_GEO = {"results": [{"name": "Trutnov", "latitude": 50.56, "longitude": 15.91, "country": "Česko", "admin1": "Královéhradecký kraj"}]}
POCASI = {"current": {"temperature_2m": 3.2, "apparent_temperature": 1.0, "weather_code": 45, "wind_speed_10m": 2.0, "is_day": 0},
          "daily": {"time": ["2026-12-25", "2026-12-26", "2026-12-27"], "weather_code": [45, 61, 61],
                    "temperature_2m_max": [5, 5, 6], "temperature_2m_min": [2, 2, 0], "precipitation_probability_max": [15, 0, 58]}}
WIKI = {"query": {"pages": {"1": {"pageid": 1, "title": "Zkušební článek", "extract": "Zástupný text pro test (bez internetu).",
                                  "description": "test", "fullurl": "https://cs.wikipedia.org/wiki/Test"}}}}


def volny_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


class _TichyHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store'); super().end_headers()


def zkopiruj_aplikaci(cil=None):
    cil = Path(cil or tempfile.mkdtemp(prefix='zpevnik-kopie-'))
    for jm in KOPIROVAT:
        z = PROJEKT / jm
        if z.is_dir(): shutil.copytree(z, cil / jm, dirs_exist_ok=True)
        elif z.exists(): shutil.copy2(z, cil / jm)
    return cil


class Server:
    """HTTP server nad kopií aplikace na volném portu (běží ve vlákně)."""
    def __init__(self, slozka=None):
        self.slozka = zkopiruj_aplikaci(slozka); self.port = volny_port()
        h = functools.partial(_TichyHandler, directory=str(self.slozka))
        self.httpd = http.server.ThreadingHTTPServer(('127.0.0.1', self.port), h)
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        self.url = f'http://127.0.0.1:{self.port}/'
    def stop(self):
        try: self.httpd.shutdown()
        except Exception: pass
        shutil.rmtree(self.slozka, ignore_errors=True)


def zastupny_internet(route):
    """Vše mimo 127.0.0.1 dostane zástupnou odpověď; nic neodchází ven."""
    u = route.request.url
    if u.startswith('http://127.0.0.1') or u.startswith('data:') or u.startswith('blob:'):
        return route.continue_()
    if 'geocoding-api.open-meteo.com' in u: return route.fulfill(status=200, content_type='application/json', body=json.dumps(POCASI_GEO))
    if 'open-meteo.com' in u: return route.fulfill(status=200, content_type='application/json', body=json.dumps(POCASI))
    if 'wikipedia.org' in u: return route.fulfill(status=200, content_type='application/json', body=json.dumps(WIKI))
    if ('youtube' in u or 'ytimg' in u) and ('.js' in u or 'iframe_api' in u or 'player_api' in u):
        return route.fulfill(status=200, content_type='application/javascript', body='/* zástupný YouTube skript (test bez internetu) */')
    if 'youtube' in u or 'ytimg' in u: return route.fulfill(status=200, content_type='text/html', body='<html><body style="background:#000"></body></html>')
    if u.endswith('.css') or 'fonts.googleapis' in u: return route.fulfill(status=200, content_type='text/css', body='')
    return route.fulfill(status=204, body='')


# Sběr chyb a měření přímo ve stránce (běží v každém rámu, i ve vnořeném zpěvníku v novém vzhledu).
SLEDOVANI = r"""
(() => {
  if (window.__zp) return;
  const z = window.__zp = {shifts: [], frames: [], longFrames: 0, errors: []};
  try { new PerformanceObserver(l => { for (const e of l.getEntries()) if (!e.hadRecentInput) z.shifts.push({v: e.value, t: performance.now(),
      src: (e.sources || []).map(s => s.node && s.node.nodeName ? (s.node.id ? '#' + s.node.id : s.node.className ? '.' + String(s.node.className).split(' ')[0] : s.node.nodeName) : '?').slice(0, 3)}); })
      .observe({type: 'layout-shift', buffered: true}); } catch (e) {}
  let last = performance.now();
  const tick = t => { const d = t - last; last = t; if (d > 70 && !document.hidden) { z.longFrames++; z.frames.push({d: Math.round(d), t: Math.round(t)}); if (z.frames.length > 400) z.frames.shift(); } requestAnimationFrame(tick); };
  requestAnimationFrame(tick);
  addEventListener('error', e => z.errors.push(String(e.message || e)));
  addEventListener('unhandledrejection', e => z.errors.push('promise: ' + String(e.reason && e.reason.message || e.reason)));
})();
"""


class Aplikace:
    """Kopie aplikace + prohlížeč. Každé otevri() = nová stránka v témže čistém profilu."""
    def __init__(self, mobil=False, viditelne=False, uvod=False, data=True, vzhled=None):
        self.mobil, self.viditelne, self.uvod, self.data, self.vzhled = mobil, viditelne, uvod, data, vzhled
        self.konzole, self.site_chyby = [], []
    def __enter__(self):
        from playwright.sync_api import sync_playwright
        self.server = Server()
        self._pw = sync_playwright().start()
        self.browser = self._pw.chromium.launch(headless=not self.viditelne)
        self.context = self.nova_kontext()
        return self
    def nova_kontext(self, mobil=None):
        opt = dict(MOBIL if (self.mobil if mobil is None else mobil) else POCITAC)
        ctx = self.browser.new_context(service_workers='block', locale='cs-CZ', timezone_id='Europe/Prague', **opt)
        ctx.set_default_timeout(6000)
        ctx.route('**/*', zastupny_internet)
        init = SLEDOVANI
        if not self.uvod: init += "\ntry{localStorage.setItem('zp-uvod','vyp')}catch(e){}"
        if self.vzhled: init += f"\ntry{{const L=JSON.parse(localStorage.getItem('zp-look')||'{{}}');L.theme='{self.vzhled}';localStorage.setItem('zp-look',JSON.stringify(L))}}catch(e){{}}"
        ctx.add_init_script(init)
        return ctx
    def sleduj(self, page):
        page.on('console', lambda m: m.type == 'error' and self.konzole.append({'text': m.text, 'url': page.url, 'cas': time.time()}))
        page.on('pageerror', lambda e: self.konzole.append({'text': 'pageerror: ' + str(e), 'url': page.url, 'cas': time.time()}))
        page.on('response', lambda r: r.status >= 400 and r.url.startswith('http://127.0.0.1') and self.site_chyby.append({'url': r.url, 'status': r.status}))
        return page
    def otevri(self, cesta='index.html', nacti_data=None):
        page = self.sleduj(self.context.new_page())
        page.goto(self.server.url + cesta, wait_until='load')
        page.wait_for_timeout(900)
        if self.data if nacti_data is None else nacti_data:
            nacti_zalohu(page)
        return page
    def __exit__(self, *a):
        for f in (lambda: self.context.close(), lambda: self.browser.close(), lambda: self._pw.stop(), lambda: self.server.stop()):
            try: f()
            except Exception: pass


def ramec(page):
    """Rám se zpěvníkem: u nového vzhledu vnořený iframe, jinak stránka sama."""
    for f in page.frames:
        if 'index.html' in f.url and f != page.main_frame: return f
    return page.main_frame


def nacti_zalohu(page, cekat=6000):
    """Naplní čistý profil kopií zálohy z GitHubu (zpevnik-online.json) přes okno „Načíst zálohu“."""
    f = ramec(page)
    try:
        f.wait_for_selector('#ghModal:not([hidden]) #ghLoad', timeout=cekat)
        f.click('#ghModal #ghLoad')
        page.wait_for_timeout(1500)
        try:  # potvrzovací dialog prohlížeče (confirm) – odsouhlasí se automaticky v ovladači/robotu
            pass
        except Exception: pass
    except Exception:
        pass
    return f


def nova_slozka_vysledku(nazev=None):
    d = VYSLEDKY / (nazev or time.strftime('%Y-%m-%d_%H-%M-%S'))
    d.mkdir(parents=True, exist_ok=True)
    return d
