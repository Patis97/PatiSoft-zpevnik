// Zvuky rozhraní: krátké jemné tóny syntetizované v prohlížeči (žádné soubory).
// Každá akce má svůj zvuk: najetí, stisk, přepnutí záložky, hodiny/kalendář, přepínač.
let ctx = null, last = {};
const KEY = 'zp-ui-sound', VOL = 'zp-ui-volume';
export const uiSound = {
  get on() { try { return localStorage.getItem(KEY) === 'on'; } catch { return false; } },
  set on(v) { try { localStorage.setItem(KEY, v ? 'on' : 'off'); } catch {} },
  get volume() { try { const v = parseFloat(localStorage.getItem(VOL)); return isNaN(v) ? .6 : v; } catch { return .6; } },
  set volume(v) { try { localStorage.setItem(VOL, String(v)); } catch {} },
};

function voice(freq, { type = 'sine', at = 0, dur = .08, gain = .12, slide = 0 } = {}) {
  const t = ctx.currentTime + at, o = ctx.createOscillator(), g = ctx.createGain();
  o.type = type; o.frequency.setValueAtTime(freq, t);
  if (slide) o.frequency.exponentialRampToValueAtTime(freq * slide, t + dur);
  const peak = gain * uiSound.volume;
  g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(Math.max(peak, .0002), t + .006);
  g.gain.exponentialRampToValueAtTime(.0001, t + dur);
  o.connect(g).connect(ctx.destination); o.start(t); o.stop(t + dur + .02);
}

const SOUNDS = {
  hover: () => voice(1650, { dur: .035, gain: .035 }),                                         // jemné ťuknutí při najetí
  press: () => { voice(420, { type: 'triangle', dur: .05, gain: .16, slide: .7 }); },          // klik při stisku
  nav: () => { voice(660, { type: 'triangle', dur: .07, gain: .1 }); voice(990, { type: 'triangle', at: .055, dur: .09, gain: .09 }); }, // přepnutí záložky
  clock: () => { voice(880, { dur: .22, gain: .09 }); voice(1320, { at: .09, dur: .3, gain: .07 }); },   // hodiny / kalendář
  close: () => { voice(1320, { dur: .12, gain: .07 }); voice(780, { at: .07, dur: .2, gain: .08, slide: .85 }); },  // zavření (kalendář) – sestupně
  toggle: () => voice(760, { type: 'square', dur: .03, gain: .05 }),                          // přepínač, volba
};

export function play(name, force = false) {
  if (!force && !uiSound.on) return;
  const now = performance.now();
  if (now - (last[name] || 0) < (name === 'hover' ? 70 : 40)) return;   // při rychlém přejíždění nepřehlušit
  last[name] = now;
  try {
    ctx = ctx || new (window.AudioContext || window.webkitAudioContext)();
    if (ctx.state === 'suspended') ctx.resume();
    SOUNDS[name]?.();
  } catch {}
}

// Připojí zvuky k dokumentu (nové rozhraní i původní obrazovky v rámu).
export function attachSounds(doc) {
  if (!doc || doc.__patisSounds) return;
  doc.__patisSounds = true;
  const target = el => el?.closest?.('a[href],button,[role=tab],[role=radio],summary,label.button,input[type=checkbox],select');
  let hovered = null;
  doc.addEventListener('pointerover', e => {
    if (e.pointerType !== 'mouse') return;
    const t = target(e.target);
    if (t && t !== hovered && !t.disabled) { hovered = t; play('hover'); }
    if (!t) hovered = null;
  }, { passive: true });
  doc.addEventListener('pointerdown', e => {
    const t = target(e.target);
    if (!t || t.disabled) return;
    if (t.matches('[data-sound=clock]')) play('clock');
    else if (t.matches('[data-sound=close]')) play('close');   // zavření kalendáře: jiný, sestupný zvuk
    else if (t.matches('[role=radio],[role=tab],input[type=checkbox]')) play('toggle');
    else if (!t.matches('aside a,nav a')) play('press');   // odkazy v liště hrají zvuk přepnutí
  }, { passive: true });
}
