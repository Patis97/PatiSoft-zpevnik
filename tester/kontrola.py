"""Kontrola obrazovky: kontrast, malé písmo, malé dotykové plochy, tlačítka bez popisku, useknuté texty, přetékání do šířky.

Samostatně:  python tester/kontrola.py [--mobil] [--novy]   → projde všechny záložky a vypíše nálezy
Z kódu:      kontrola.zkontroluj(page, mobil) → seznam nálezů (dict)
"""
import json, sys
from pathlib import Path

JS = r"""
(mobil) => {
  const out = [], seen = new Set();
  const lum = c => { const m = c.match(/[\d.]+/g); if (!m) return null; let [r, g, b, a] = m.map(Number); if (a === undefined) a = 1;
    const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }; return {L: .2126 * f(r) + .7152 * f(g) + .0722 * f(b), a, rgb: [r, g, b]}; };
  const bgOf = el => { for (let e = el; e; e = e.parentElement) { const cs = getComputedStyle(e); if (cs.backgroundImage !== 'none' && !cs.backgroundImage.startsWith('url')) return null;
      const c = lum(cs.backgroundColor); if (c && c.a > .85) return c; } return lum(getComputedStyle(document.documentElement).backgroundColor) || {L: 0, a: 1}; };
  const vis = el => { const r = el.getBoundingClientRect(), cs = getComputedStyle(el); return r.width > 1 && r.height > 1 && cs.visibility !== 'hidden' && cs.display !== 'none' && +cs.opacity > .05 && !el.closest('[hidden],[aria-hidden=true]') && r.bottom > 0 && r.top < innerHeight; };
  const name = el => (el.id ? '#' + el.id : el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className.split(' ')[0] : '')) + ' „' + (el.innerText || el.getAttribute('aria-label') || el.value || '').replace(/\s+/g, ' ').trim().slice(0, 40) + '“';
  const add = (typ, el, info) => { const k = typ + name(el); if (seen.has(k)) return; seen.add(k); out.push({typ, prvek: name(el), info}); };
  // texty: kontrast, malé písmo, useknutí
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n, pocet = 0;
  while ((n = walker.nextNode()) && pocet < 4000) {
    if (!n.textContent.trim()) continue; const el = n.parentElement; if (!el || !vis(el)) continue; pocet++;
    const cs = getComputedStyle(el), fs = parseFloat(cs.fontSize);
    if (fs < 11.5) add('malé písmo', el, fs.toFixed(1) + ' px');
    const fg = lum(cs.color), bg = bgOf(el);
    if (fg && bg && fg.a > .3) { const hi = Math.max(fg.L, bg.L), lo = Math.min(fg.L, bg.L), k = (hi + .05) / (lo + .05);
      const velke = fs >= 24 || (fs >= 18.5 && +cs.fontWeight >= 700); if (k < (velke ? 3 : 4.5)) add('nízký kontrast', el, k.toFixed(2) + ':1 (' + cs.color + ' na pozadí)'); }
  }
  for (const el of document.querySelectorAll('*')) {
    if (!vis(el)) continue; const cs = getComputedStyle(el);
    if ((cs.textOverflow === 'ellipsis' || cs.overflow === 'hidden' || cs.overflowX === 'hidden') && el.scrollWidth > el.clientWidth + 2 && el.innerText && el.innerText.trim() && el.children.length < 3) add('useknutý text', el, el.scrollWidth + ' > ' + el.clientWidth + ' px');
  }
  // ovládací prvky: popisek, velikost
  for (const el of document.querySelectorAll('button,a[href],input,select,textarea,[role=button]')) {
    if (!vis(el)) continue; const r = el.getBoundingClientRect();
    const label = (el.getAttribute('aria-label') || el.innerText || el.title || el.value || el.placeholder || (el.labels && el.labels[0] && el.labels[0].innerText) || '').trim();
    if (!label && el.type !== 'hidden') add('bez popisku', el, el.tagName.toLowerCase());
    const min = mobil ? 40 : 24; if (el.type !== 'range' && (r.width < min || r.height < min) && !(el.tagName === 'A' && getComputedStyle(el).display === 'inline')) add('malá dotyková plocha', el, Math.round(r.width) + '×' + Math.round(r.height) + ' px');
  }
  const sw = document.documentElement.scrollWidth;
  if (sw > innerWidth + 1) { out.push({typ: 'přetéká do šířky', prvek: 'stránka', info: sw + ' px > okno ' + innerWidth + ' px'});
    for (const el of document.querySelectorAll('body *')) { const r = el.getBoundingClientRect(); if (r.right > innerWidth + 2 && vis(el) && r.width < innerWidth * 1.5) { add('přetéká do šířky', el, 'pravý okraj ' + Math.round(r.right) + ' px'); if (out.length > 200) break; } } }
  return out.slice(0, 300);
}
"""


def zkontroluj(page, mobil=False):
    vse = []
    for f in page.frames:
        try:
            for x in f.evaluate(JS, mobil):
                x['ram'] = 'vnořený zpěvník' if f != page.main_frame else 'stránka'; vse.append(x)
        except Exception as e:
            vse.append({'typ': 'kontrola selhala', 'prvek': f.url, 'info': str(e)[:200], 'ram': ''})
    return vse


def text(nalezy):
    if not nalezy: return 'kontrola: bez nálezů'
    from collections import Counter
    c = Counter(x['typ'] for x in nalezy)
    radky = ['kontrola: ' + ', '.join(f'{k} {v}×' for k, v in c.items())]
    for x in nalezy[:60]: radky.append(f'- {x["typ"]}: {x["prvek"]} – {x["info"]} ({x["ram"]})')
    if len(nalezy) > 60: radky.append(f'… a dalších {len(nalezy) - 60}')
    return '\n'.join(radky)


if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from zaklad import Aplikace, ramec, nova_slozka_vysledku
    mobil, novy = '--mobil' in sys.argv, '--novy' in sys.argv
    out = nova_slozka_vysledku('kontrola_' + __import__('time').strftime('%Y-%m-%d_%H-%M-%S'))
    vysl = {}
    with Aplikace(mobil=mobil) as app:
        p = app.otevri('novy/' if novy else 'index.html')
        f = ramec(p)
        tabs = [b.get_attribute('data-t') for b in f.locator('#nav [data-t]').all()]
        for t in tabs:
            f.locator(f'#nav [data-t={t}]').evaluate('e => e.click()'); p.wait_for_timeout(600)
            vysl[t] = zkontroluj(p, mobil); print(f'== {t} ==\n' + text(vysl[t]))
    (out / 'kontrola.json').write_text(json.dumps(vysl, ensure_ascii=False, indent=1), encoding='utf-8')
    print('uloženo:', out / 'kontrola.json')
