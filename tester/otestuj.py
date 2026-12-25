"""Robot: proklikne zpěvník jako uživatel, u každého kroku natáčí obrazovku a hledá neklid a chyby.

    python tester/otestuj.py              # běžný průchod (záložky, píseň, okna, nový vzhled)
    python tester/otestuj.py --rychle     # jen přepínání obrazovek
    python tester/otestuj.py --vse        # navíc průzkumník, zlobivý uživatel a galerie (pruzkum.py)
    python tester/otestuj.py --okno       # viditelný prohlížeč
    python tester/otestuj.py --bez-reportu# report na konci neotevírat

Hledá: mihnutí předchozí obrazovky, prázdnou obrazovku od 250 ms, obsah naskakující dodatečně, obsah dorážející po 900 ms,
poskakování prvků (layout shift od 0,02), sekání (snímky delší než 70 ms), chyby konzole/stránky/sítě, kroky, které nejdou provést.
Záložky bere přímo z nabídky aplikace (#nav [data-t] a záložky nového vzhledu), takže nové testuje sám.
Výsledek: tester/vysledky/<datum-čas>/report.html (pro člověka) a report.json (pro agenty).
"""
import base64, io, json, os, sys, threading, time, traceback, webbrowser
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from zaklad import Aplikace, ramec, nova_slozka_vysledku
from PIL import Image, ImageChops, ImageStat

PRAH = 6.0          # průměrný rozdíl (0–255) na zmenšeném obrázku, od kterého je to „viditelná změna“
PRAZDNO_SD = 3.0    # směrodatná odchylka jasu, pod kterou je obrazovka „prázdná“ (jednobarevná)


class Hlidac:
    """Zamrzlý krok ukončí test a zapíše, na čem zamrzl."""
    def __init__(self, out, limit=90):
        self.out, self.limit, self.krok, self.od = out, limit, 'start', time.time()
        threading.Thread(target=self._bez, daemon=True).start()
    def nastav(self, krok): self.krok, self.od = krok, time.time()
    def _bez(self):
        while True:
            time.sleep(2)
            if time.time() - self.od > self.limit:
                (self.out / 'zamrzlo.json').write_text(json.dumps({'krok': self.krok, 'sekund': round(time.time() - self.od)}, ensure_ascii=False), encoding='utf-8')
                print(f'\n!!! ZAMRZLO na kroku: {self.krok} (víc než {self.limit} s) – zapsáno do zamrzlo.json', flush=True)
                os._exit(3)


def maly(img):  # pro porovnání: 96×60, odstíny šedi
    return img.convert('L').resize((96, 60))


def rozdil(a, b): return ImageStat.Stat(ImageChops.difference(a, b)).mean[0]


class Robot:
    def __init__(self, out, app, hlidac):
        self.out, self.app, self.h = out, app, hlidac
        self.kroky, self.n = [], 0
        (out / 'snimky').mkdir(exist_ok=True)

    # ── natáčení jednoho kroku ──
    def krok(self, nazev, obrazovka, akce, page, cekat=1500):
        self.h.nastav(nazev); self.n += 1; idx = self.n
        print(f'[{idx:02d}] {nazev}', flush=True)
        z = {'cislo': idx, 'nazev': nazev, 'obrazovka': obrazovka, 'ok': True, 'problemy': [], 'snimky': {}}
        k0, s0 = len(self.app.konzole), len(self.app.site_chyby)
        pred = Image.open(io.BytesIO(page.screenshot()))
        p_pred = self.out / 'snimky' / f'{idx:02d}-a-pred.png'; pred.save(p_pred); z['snimky']['pred'] = str(p_pred.relative_to(self.out))
        snim = []
        cdp = page.context.new_cdp_session(page)
        def na_snimek(ev):
            try:
                snim.append((time.time(), ev['data'])); cdp.send('Page.screencastFrameAck', {'sessionId': ev['sessionId']})
            except Exception: pass
        cdp.on('Page.screencastFrame', na_snimek)
        for f in page.frames:
            try: f.evaluate('() => { if (window.__zp) { window.__zp.shifts = []; window.__zp.frames = []; } }')
            except Exception: pass
        cdp.send('Page.startScreencast', {'format': 'jpeg', 'quality': 50, 'maxWidth': 720, 'maxHeight': 720, 'everyNthFrame': 1})
        page.wait_for_timeout(120)
        t0 = time.time()
        try:
            akce()
        except Exception as e:
            z['ok'] = False
            z['problemy'].append({'typ': 'krok nejde provést', 'popis': str(e).splitlines()[0][:300]})
        page.wait_for_timeout(cekat)
        try: cdp.send('Page.stopScreencast')
        except Exception: pass
        try: cdp.detach()
        except Exception: pass
        po = Image.open(io.BytesIO(page.screenshot()))
        p_po = self.out / 'snimky' / f'{idx:02d}-z-po.png'; po.save(p_po); z['snimky']['po'] = str(p_po.relative_to(self.out))
        z['trvani_ms'] = round((time.time() - t0) * 1000)
        self.rozbor(z, pred, po, [(t - t0, d) for t, d in snim if t >= t0 - .05], idx)
        # posuny rozvržení a dlouhé snímky ze stránky (i z vnořeného rámu)
        shifts, frames = [], []
        for f in page.frames:
            try:
                d = f.evaluate('() => window.__zp ? {s: window.__zp.shifts, f: window.__zp.frames} : null')
                if d: shifts += d['s']; frames += d['f']
            except Exception: pass
        cls = sum(x['v'] for x in shifts)
        if cls >= .02:
            zdroje = sorted({s for x in shifts for s in x.get('src', [])})[:6]
            z['problemy'].append({'typ': 'poskakování prvků', 'popis': f'layout shift {cls:.3f} (prvky: {", ".join(zdroje) or "?"})', 'hodnota': round(cls, 3)})
        dlouhe = [x['d'] for x in frames]
        if dlouhe:
            z['problemy'].append({'typ': 'sekání', 'popis': f'{len(dlouhe)} snímků delších než 70 ms (nejdelší {max(dlouhe)} ms)', 'hodnota': max(dlouhe)})
        for x in self.app.konzole[k0:]: z['problemy'].append({'typ': 'chyba v konzoli', 'popis': x['text'][:300]})
        for x in self.app.site_chyby[s0:]: z['problemy'].append({'typ': 'chybná odpověď serveru', 'popis': f'{x["status"]} {x["url"]}'})
        for f in page.frames:
            try:
                for e in f.evaluate('() => window.__zp ? window.__zp.errors.splice(0) : []'):
                    z['problemy'].append({'typ': 'chyba stránky', 'popis': e[:300]})
            except Exception: pass
        try:
            t = ramec(page).evaluate('() => document.body.innerText')
            for slovo in ('undefined', 'NaN', '[object Object]', 'TypeError', 'ReferenceError'):
                if slovo in t: z['problemy'].append({'typ': 'chybová hláška na obrazovce', 'popis': f'na obrazovce je „{slovo}“'})
        except Exception: pass
        if z['problemy']: print('     → ' + '; '.join(p['typ'] for p in z['problemy']), flush=True)
        self.kroky.append(z)
        return z

    def rozbor(self, z, pred, po, snim, idx):
        if not snim: return
        A, Z = maly(pred), maly(po)
        celk = rozdil(A, Z)
        obr = []
        for t, d in snim:
            try: obr.append((t, Image.open(io.BytesIO(base64.b64decode(d)))))
            except Exception: pass
        if not obr: return
        mal = [(t, maly(i)) for t, i in obr]
        # prázdná obrazovka (jednobarevná) od 250 ms
        prazdne_od, nejdelsi = None, 0
        for t, m in mal:
            sd = ImageStat.Stat(m).stddev[0]
            if sd < PRAZDNO_SD and ImageStat.Stat(A).stddev[0] >= PRAZDNO_SD:
                prazdne_od = t if prazdne_od is None else prazdne_od
            else:
                if prazdne_od is not None: nejdelsi = max(nejdelsi, t - prazdne_od); prazdne_od = None
        if prazdne_od is not None: nejdelsi = max(nejdelsi, mal[-1][0] - prazdne_od)
        if nejdelsi >= .25: z['problemy'].append({'typ': 'prázdná obrazovka', 'popis': f'{round(nejdelsi * 1000)} ms jednobarevná obrazovka při přechodu', 'hodnota': round(nejdelsi * 1000)})
        # mihnutí předchozí obrazovky: obraz se změnil a pak se na chvíli vrátil k původnímu
        if celk > PRAH * 1.5:
            zmenil = False
            for t, m in mal:
                dA, dZ = rozdil(m, A), rozdil(m, Z)
                if dA > PRAH * 1.5 and dZ < dA: zmenil = True
                elif zmenil and dA < PRAH * .5 and dZ > PRAH * 1.5 and t > .03:
                    z['problemy'].append({'typ': 'mihnutí předchozí obrazovky', 'popis': f'v {round(t * 1000)} ms se na chvíli vrátil původní obraz', 'hodnota': round(t * 1000)}); break
        # obsah naskakující dodatečně / dorážející po 900 ms
        zmeny = []
        for (t1, m1), (t2, m2) in zip(mal, mal[1:]):
            d = rozdil(m1, m2)
            if d > PRAH: zmeny.append((t2, d))
        if zmeny:
            posl = zmeny[-1][0]
            if posl > .9: z['problemy'].append({'typ': 'obsah doráží po 900 ms', 'popis': f'poslední viditelná změna v {round(posl * 1000)} ms', 'hodnota': round(posl * 1000)})
            vlny, last = [], -1
            for t, d in zmeny:
                if t - last > .15: vlny.append(t)
                last = t
            velke = [t for t, d in zmeny if d > PRAH * 2.5 and t > .2]
            if len(vlny) >= 3 or velke:
                z['problemy'].append({'typ': 'náhlý skok obrazu', 'popis': f'obraz se měnil ve {len(vlny)} vlnách ({", ".join(str(round(t * 1000)) for t in vlny[:5])} ms)' + (f', velký skok v {round(velke[0] * 1000)} ms' if velke else ''), 'hodnota': len(vlny)})
        # filmový pás: až 6 snímků pro důkaz
        if obr and (z['problemy'] or celk > PRAH):
            vyber = [obr[round(i * (len(obr) - 1) / 5)] for i in range(min(6, len(obr)))] if len(obr) > 1 else obr
            z['snimky']['film'] = []
            for i, (t, im) in enumerate(vyber):
                p = self.out / 'snimky' / f'{idx:02d}-film-{i}-{round(t * 1000)}ms.jpg'; im.convert('RGB').save(p, quality=70)
                z['snimky']['film'].append(str(p.relative_to(self.out)))

    # ── průchody ──
    def zalozky_stara(self, page):
        f = ramec(page)
        tabs = [(b.get_attribute('data-t'), (b.inner_text() or '').split('\n')[0].strip()) for b in f.locator('#nav [data-t]').all()]
        for t, nazev in tabs + tabs[:1]:
            self.krok(f'záložka {nazev}', t, lambda t=t: f.locator(f'#nav [data-t={t}]').click(), page)
        return tabs

    def zalozky_novy(self, page):
        tabs = [(a.get_attribute('href'), a.inner_text().strip()) for a in page.locator('header nav a').all()]
        for h, nazev in tabs + tabs[:1]:
            self.krok(f'nový vzhled: záložka {nazev}', 'novy' + h, lambda h=h: page.locator(f'header nav a[href="{h}"]').click(), page)
        self.krok('nový vzhled: Nastavení', 'novy#settings', lambda: page.locator('header a[href="#settings"]').click(), page)
        return tabs

    def pisen(self, page):
        f = ramec(page)
        self.krok('Skladby', 'songs', lambda: f.locator('#nav [data-t=songs]').click(), page)
        self.krok('otevřít první písničku', 'song', lambda: f.locator('#songs button[data-k]').first.click(), page)
        self.krok('transpozice +1', 'song', lambda: f.locator('#tUp').click(), page, 700)
        self.krok('transpozice zpět', 'song', lambda: f.locator('#tDn').click(), page, 700)
        self.krok('kapodastr +1', 'song', lambda: f.locator('#cUp').click(), page, 700)
        self.krok('vynulovat', 'song', lambda: f.locator('#reset').click(), page, 700)
        self.krok('písmo větší', 'song', lambda: f.locator('#fsUp').click(), page, 700)
        self.krok('písmo menší', 'song', lambda: f.locator('#fsDn').click(), page, 700)
        self.krok('jen text', 'song', lambda: f.locator('#hide').click(), page, 700)
        self.krok('jen text zpět', 'song', lambda: f.locator('#hide').click(), page, 700)
        self.krok('další písnička (šipka)', 'song', lambda: page.keyboard.press('ArrowRight'), page)
        self.krok('režim soustředění', 'focus', lambda: f.locator('#focusBtn').click(), page)
        self.krok('zavřít soustředění (Esc)', 'song', lambda: page.keyboard.press('Escape'), page)
        self.krok('upravit', 'edit', lambda: f.locator('#editBtn').click(), page)
        self.krok('zrušit úpravu', 'song', lambda: f.locator('#eCancel').click(), page)
        self.krok('zpět na seznam', 'songs', lambda: f.locator('#back').click(), page)

    def okna(self, page):
        f = ramec(page)
        for id_btn, nazev in (('#skinBtn', 'Vzhled'), ('#dataBtn', 'Data a záloha'), ('#verBtn', 'Verze')):
            if f.locator(id_btn).count() and f.locator(id_btn).is_visible():
                self.krok(f'okno {nazev}', 'modal', lambda b=id_btn: f.locator(b).click(), page, 900)
                self.krok(f'zavřít okno {nazev} (Esc)', 'modal', lambda: page.keyboard.press('Escape'), page, 700)
        self.krok('Domů', 'home', lambda: f.locator('#nav [data-t=home]').click(), page)
        self.krok('kalendář', 'modal', lambda: f.locator('#calOpen').click(), page, 900)
        self.krok('zavřít kalendář', 'modal', lambda: page.keyboard.press('Escape'), page, 700)


def report_html(out, data):
    def img(p): return f'<a href="{p}"><img src="{p}" loading="lazy"></a>'
    rows = []
    for k in data['kroky']:
        pr = ''.join(f'<li><b>{x["typ"]}</b> – {x["popis"]}</li>' for x in k['problemy']) or '<li class="ok">bez problémů</li>'
        film = ''.join(img(p) for p in k['snimky'].get('film', []))
        rows.append(f'<section class="{"bad" if k["problemy"] else "good"}"><h3>{k["cislo"]}. {k["nazev"]} <small>{k["obrazovka"]} · {k.get("trvani_ms", "?")} ms</small></h3>'
                    f'<ul>{pr}</ul><div class="pas">{img(k["snimky"]["pred"])}{img(k["snimky"]["po"])}</div>'
                    + (f'<details><summary>filmový pás</summary><div class="pas">{film}</div></details>' if film else '') + '</section>')
    s = data['souhrn']
    pr_typy = ''.join(f'<li>{t}: {n}×</li>' for t, n in s['podle_typu'].items()) or '<li>žádné</li>'
    html = f"""<!doctype html><html lang="cs"><meta charset="utf-8"><title>Test zpěvníku {data['start']}</title>
<style>body{{font:15px/1.5 system-ui,sans-serif;background:#0b0a12;color:#e9e7f3;margin:0;padding:24px;max-width:1300px;margin:auto}}
h1{{font-weight:600}}section{{border:1px solid #2a2838;border-radius:10px;padding:12px 16px;margin:10px 0;background:#15131f}}
section.bad{{border-color:#7a3b3b}}h3{{margin:0 0 6px;font-weight:600}}small{{color:#9a97ad;font-weight:400}}
.pas{{display:flex;gap:8px;flex-wrap:wrap}}.pas img{{height:150px;border:1px solid #2a2838;border-radius:6px}}li.ok{{color:#6ee7b7}}a{{color:#33bbcf}}</style>
<h1>Test zpěvníku – {data['start']}</h1><p>Kroků: {s['kroku']} · s problémem: {s['s_problemem']} · nešly provést: {s['neproslo']} · přepínač: {' '.join(data['prepinace']) or 'běžný'}</p>
<h2>Problémy podle druhu</h2><ul>{pr_typy}</ul>{''.join(rows)}</html>"""
    (out / 'report.html').write_text(html, encoding='utf-8')


def main():
    arg = sys.argv[1:]
    out = nova_slozka_vysledku()
    h = Hlidac(out)
    data = {'start': time.strftime('%Y-%m-%d %H:%M:%S'), 'prepinace': arg, 'kroky': []}
    print('Výsledky:', out, flush=True)
    try:
        with Aplikace(viditelne='--okno' in arg) as app:
            r = Robot(out, app, h)
            h.nastav('otevření aplikace'); page = app.otevri('index.html')
            r.zalozky_stara(page)
            if '--rychle' not in arg:
                r.pisen(page); r.okna(page)
            h.nastav('otevření nového vzhledu'); p2 = app.otevri('novy/', nacti_data=False)
            r.zalozky_novy(p2)
            if '--rychle' not in arg:
                f2 = ramec(p2)
                r.krok('nový vzhled: kalendář z hodin', 'novy-modal', lambda: p2.locator('header button[aria-expanded]').click(), p2, 900)
                r.krok('nový vzhled: kalendář znovu (zavřít)', 'novy-modal', lambda: p2.locator('header button[aria-expanded]').click(), p2, 700)
                r.krok('nový vzhled: schovat panel', 'novy', lambda: p2.locator('button[aria-label="Schovat panel"]').click(), p2, 900)
                r.krok('nový vzhled: ukázat panel', 'novy', lambda: p2.locator('button[aria-label="Ukázat panel"]').click(), p2, 900)
                r.krok('nový vzhled: hledat z panelu', 'novy', lambda: p2.locator('aside button[aria-label="Hledat písničku"]').click(), p2)
            data['kroky'] = r.kroky
            if '--vse' in arg:
                h.limit = 600
                import pruzkum
                h.nastav('průzkumník'); data['pruzkum'] = pruzkum.pruzkumnik(app, out, h)
                h.nastav('zlobivý uživatel'); data['zlobil'] = pruzkum.zlobil(app, out, h)
                h.nastav('galerie'); data['galerie'] = pruzkum.galerie(app, out, h)
    except SystemExit: raise
    except Exception as e:
        data['pad'] = traceback.format_exc()
        print('ROBOT SPADL:\n' + data['pad'], flush=True)
    from collections import Counter
    c = Counter(p['typ'] for k in data['kroky'] for p in k['problemy'])
    data['souhrn'] = {'kroku': len(data['kroky']), 's_problemem': sum(1 for k in data['kroky'] if k['problemy']),
                      'neproslo': sum(1 for k in data['kroky'] if not k['ok']), 'podle_typu': dict(c)}
    (out / 'report.json').write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
    report_html(out, data)
    print(f'\nHotovo: {data["souhrn"]["kroku"]} kroků, s problémem {data["souhrn"]["s_problemem"]}. Report: {out / "report.html"}', flush=True)
    if '--bez-reportu' not in arg:
        try: webbrowser.open((out / 'report.html').as_uri())
        except Exception: pass


if __name__ == '__main__':
    main()
