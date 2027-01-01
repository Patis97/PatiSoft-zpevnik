import {useEffect,useLayoutEffect,useRef,useState} from 'react';
import {createPortal} from 'react-dom';
import {motion,AnimatePresence} from 'motion/react';
import {Ico,EASE} from './ui.jsx';
import {Logo,LogoDots} from './Logo.jsx';
import Settings,{SINGLE} from './Settings.jsx';
import mottoImg from './motto.png';   // motto psané rukou (podle předlohy od Patise), bílé na průhledném
import Guitars from './Guitars.jsx';
import pSvg from './p.svg?raw';
import {attachSounds,play} from './uisound.js';

// Záložky nahoře v záhlaví (jako přehled v CRM): obrazovky zatím běží z původní verze v rámu, Nastavení je nové.
const TABS=[{label:'Domů',icon:'home',v:'home'},{label:'Skladby',icon:'songs',v:'songs'},{label:'Zpěvníky',icon:'books',v:'books'},{label:'Akordy',icon:'chords',v:'chords'},{label:'Ladička',icon:'tuner',v:'tuner'},{label:'Metronom',icon:'metro',v:'metro'}];
const SET={label:'Nastavení',icon:'gear',v:'settings'},ALL=[...TABS,SET];
const GONE=' pointer-events-none opacity-0';
const LOOK_KEY='zp-look',readLook=()=>{let L={};try{L=JSON.parse(localStorage.getItem(LOOK_KEY)||'{}');}catch{}return {theme:L.theme||'dark',color:L.color||'teal',skin:L.skin||'patisoft',guitars:L.guitars||'on'};};
// po obnovení (i otevření) stránky vždy začít na Domů – bez přeskakování mezi záložkami
// okno zpěvníku má jméno – tlačítko „Do zpěvníku“ (window.open(…,'patisuv-zpevnik')) pak použije tuhle otevřenou kartu, ne novou
try{window.name='patisuv-zpevnik';}catch{}
// příjem písničky z cizí stránky: #prijem → stránka, která písničku poslala (opener), dostane „kapo-ready“ a pošle ji; předá se rámu
const prijem={song:null,deliver:null};
function startPrijem(){const o=window.opener;if(!o)return;let got=false,n=0;
  const f=e=>{const d=e.data;if(got||!d||d.type!=='kapo-song'||typeof d.html!=='string')return;got=true;removeEventListener('message',f);handOff(d);};
  addEventListener('message',f);const t=setInterval(()=>{try{o.postMessage('kapo-ready','*');}catch{}if(got||++n>40)clearInterval(t);},300);}
// Prohlížeč nedovolí cizí stránce najít už otevřenou kartu zpěvníku podle jména, tlačítko proto otevře novou kartu.
// Ta se kanálem BroadcastChannel zeptá, jestli už zpěvník běží jinde: když ano, pošle písničku tam a sama se zavře.
const bc=(()=>{try{return new BroadcastChannel('patisuv-zpevnik');}catch{return null;}})();
let pong=false;const baseTitle=document.title;
bc&&bc.addEventListener('message',e=>{const m=e.data||{};
  if(m.t==='ping')bc.postMessage({t:'pong'});
  else if(m.t==='pong')pong=true;
  else if(m.t==='song'&&m.d){prijem.song=m.d;prijem.deliver?.();document.title='● Nová písnička – '+baseTitle;try{window.focus();}catch{}
    const back=()=>{if(!document.hidden){document.title=baseTitle;document.removeEventListener('visibilitychange',back);}};document.addEventListener('visibilitychange',back);back();}});
function handOff(d){if(!bc){prijem.song=d;prijem.deliver?.();return;}pong=false;bc.postMessage({t:'ping'});
  setTimeout(()=>{if(pong){bc.postMessage({t:'song',d});document.body.innerHTML='<p style="font:600 18px system-ui;color:#ccc;padding:40px">Písnička je v už otevřeném zpěvníku – přepni se na jeho kartu.</p>';setTimeout(()=>{try{window.close();}catch{}},150);}
    else{prijem.song=d;prijem.deliver?.();}},350);}
const wasPrijem=location.hash==='#prijem';
addEventListener('hashchange',()=>{if(location.hash==='#prijem'){history.replaceState(null,'',location.pathname+'#songs');startPrijem();}});   // už otevřená karta: jen změna adresy, bez načtení znovu
if(location.hash)history.replaceState(null,'',location.pathname+location.search);
if(wasPrijem)startPrijem();
const useHash=()=>{const [h,setH]=useState(location.hash.slice(1));useEffect(()=>{const f=()=>setH(location.hash.slice(1));addEventListener('hashchange',f);return()=>removeEventListener('hashchange',f);},[]);return h;};

// Záložky s „pilulkou“: přední hrana vyrazí první a rychleji, zadní ji dotáhne – při přesunu se pilulka natáhne.
function Tabs({view}){
  const box=useRef(null),prev=useRef(null),[edge,setEdge]=useState(null);
  const measure=snap=>{const el=box.current?.querySelector('[aria-current=page]');if(!el){setEdge(null);prev.current=null;return;}
    const l=el.offsetLeft,r=box.current.clientWidth-(el.offsetLeft+el.offsetWidth);
    setEdge({l,r,snap:snap||prev.current==null,right:prev.current!=null&&l>prev.current});prev.current=l;};
  useLayoutEffect(()=>measure(false),[view]);
  useEffect(()=>{const ro=new ResizeObserver(()=>measure(true));ro.observe(box.current);document.fonts?.ready.then(()=>measure(true));return()=>ro.disconnect();},[]);
  const slow={duration:.55,ease:[.65,0,.35,1]},fast={duration:.36,ease:[.22,1,.36,1]};
  return <nav ref={box} aria-label="Hlavní menu" className="relative hidden items-center rounded-full border border-line bg-field p-1 lg:flex">
    {edge&&<motion.span aria-hidden="true" className="absolute inset-y-1 rounded-full bg-track shadow-[inset_0_1px_0_rgba(255,255,255,.08),0_4px_14px_rgba(0,0,0,.25)] ring-1 ring-inset ring-white/5" initial={false}
      animate={{left:edge.l,right:edge.r}} transition={edge.snap?{duration:0}:{left:edge.right?slow:fast,right:edge.right?fast:slow}}/>}
    {TABS.map(t=>{const on=t.v===view;return <a key={t.v} href={'#'+t.v} aria-current={on?'page':undefined} className={`relative z-[1] rounded-full px-4 py-1.5 text-[13px] font-medium transition-colors duration-300 ${on?'text-ink':'text-muted hover:text-ink'}`}>{t.label}</a>;})}
  </nav>;
}

// Tlačítko panelu – definované mimo panel, aby se při ukázání popisku neměnilo (jinak by se klik ztratil).
function RailBtn({icon,label,onClick,children,toggle}){
  return <button type="button" data-toggle={toggle?'':undefined} aria-label={label} onClick={onClick} className="grid h-10 w-10 place-items-center rounded-full text-muted transition-colors hover:bg-track hover:text-ink">{children||<Ico n={icon} className="h-[18px] w-[18px]"/>}</button>;
}
// Slunce a měsíc: při přepnutí se jedno plynule otočí a zmenší, druhé vyjede a rozsvítí.
function ThemeIco({theme}){
  const sun=theme==='dark';
  return <span className="relative grid h-[18px] w-[18px] place-items-center">
    <AnimatePresence initial={false}><motion.span key={sun?'sun':'moon'} className="absolute inset-0 grid place-items-center"
      initial={{opacity:0,rotate:sun?-90:90,scale:.4}} animate={{opacity:1,rotate:0,scale:1}} exit={{opacity:0,rotate:sun?90:-90,scale:.4}} transition={{duration:.45,ease:[.22,1,.36,1]}}>
      <Ico n={sun?'sun':'moon'} className="h-[18px] w-[18px]"/></motion.span></AnimatePresence></span>;
}
// Úzký panel s ikonami vlevo: jen akce, které nejsou jinde (záložky nahoře, nastavení vpravo nahoře).
// Popisek je na vlastní vrstvě, jen se posouvá a prolíná (žádné pruhy).
function Rail({hide,off,act,theme,ver,single,lock}){
  const [tip,setTip]=useState(null);
  const show=(el,kb)=>{if(!el||(kb&&!el.matches(':focus-visible'))){setTip(null);return;}const r=el.getBoundingClientRect(),l=el.getAttribute('aria-label');setTip(t=>t&&t.l===l?t:{l,x:r.right+12,y:r.top+r.height/2});};
  return <><aside onMouseOver={e=>show(e.target.closest('button'))} onMouseLeave={()=>setTip(null)} onFocus={e=>show(e.target.closest('button'),true)} onBlur={()=>setTip(null)} onClick={()=>setTip(null)}
    inert={hide||off||lock} className={`glass fixed bottom-3 left-3 top-[var(--rail-top)] z-30 hidden w-[60px] flex-col items-center gap-1.5 rounded-[30px] py-3 transition-[opacity,transform] duration-300 ease-[cubic-bezier(.22,1,.36,1)] lg:flex${hide?GONE:''}${off?' pointer-events-none -translate-x-[84px] opacity-0':''}`}>
    <RailBtn icon="search" label="Hledat písničku" onClick={()=>act({zpSearch:1})}/>
    <RailBtn icon="plus" label="Nová písnička" onClick={()=>act({zpNew:1})}/>
    <RailBtn icon="link" label="Písnička z odkazu" toggle onClick={()=>act({zpLink:1})}/>
    <span className="mt-auto"/>
    <RailBtn icon="data" label="Data a záloha" toggle onClick={()=>act({zpOpen:'data'})}/>
    <RailBtn label={single?'Tento vzhled stránek má jen jednu podobu':theme==='dark'?'Světlý vzhled':'Tmavý vzhled'} onClick={()=>single?play('press'):act({theme:1})}><span className={single?'opacity-40':''}><ThemeIco theme={theme}/></span></RailBtn>
    {/* lesklé P z loga a verze – klik ukáže, co je nového */}
    <button type="button" data-toggle="" aria-label={`Verze ${ver||''} – co je nového`} onClick={()=>act({zpOpen:'ver'})} className="mt-2 flex w-[48px] flex-col items-center justify-center gap-1.5 rounded-2xl pb-1.5 pt-2 text-center transition-colors hover:bg-track">
      <span className="block h-6 w-6 translate-x-[2px]" aria-hidden="true" dangerouslySetInnerHTML={{__html:pSvg}}/>
      <span className="text-[13px] font-bold tabular-nums leading-none text-muted">{ver||''}</span>
      <span className="text-[10px] leading-none text-dim" title="© PatiSoft 2026">©</span></button>
  </aside>
  {createPortal(<span role="tooltip" aria-hidden={!(tip&&!hide)} style={{transform:`translate3d(${tip?.x??-999}px,${tip?.y??-999}px,0) translateY(-50%)`,opacity:tip&&!hide?1:0,willChange:'transform,opacity',transition:'opacity .15s'}}
    className="pointer-events-none fixed left-0 top-0 z-50 whitespace-nowrap rounded-lg border border-line bg-sheet px-2.5 py-1.5 text-xs font-medium text-ink shadow-md">{tip?.l||''}</span>,document.body)}</>;
}

// Kulaté tlačítko v záhlaví vpravo.
const Round=({icon,label,onClick,href})=>{const c='grid h-10 w-10 shrink-0 place-items-center rounded-full border border-line bg-field text-muted transition-colors hover:bg-track hover:text-ink';
  return href?<a href={href} aria-label={label} title={label} className={c}><Ico n={icon} className="h-[18px] w-[18px]"/></a>:<button type="button" aria-label={label} title={label} onClick={onClick} className={c}><Ico n={icon} className="h-[18px] w-[18px]"/></button>;};

function useNow(){const [now,setNow]=useState(new Date());useEffect(()=>{const i=setInterval(()=>setNow(new Date()),1000);return()=>clearInterval(i);},[]);return now;}

export default function App(){
  const [look,setLookState]=useState(readLook);
  const frame=useRef(null),top=useRef(null),ready=useRef(false),childView=useRef(null),lastFrame=useRef('home');
  const [railOff,setRailOffState]=useState(()=>{try{return localStorage.getItem('zp-panel')==='skryty';}catch{return false;}});
  function setRailOff(v){setRailOffState(v);try{localStorage.setItem('zp-panel',v?'skryty':'');}catch{}}
  const [info,setInfo]=useState(null),[calOpen,setCalOpen]=useState(false),[focus,setFocus]=useState(false),[more,setMore]=useState(false),[peek,setPeek]=useState(false),[songBack,setSongBack]=useState(null),[frameSrc]=useState(()=>{const v=location.hash.slice(1);return '../index.html?embed'+(v&&v!=='settings'&&v!=='home'?'&view='+encodeURIComponent(v):'');}),[up,setUp]=useState(false),[mainEl,setMain]=useState(null),[fmodal,setFmodal]=useState(false),peekT=useRef(0),lastBtn=useRef(null);
  const send=msg=>{try{frame.current?.contentWindow?.postMessage(msg,location.origin);}catch{}};
  const hash=useHash(),cur=ALL.find(i=>i.v===hash)||ALL[0],view=cur.v,inFrame=view!=='settings';
  if(inFrame)lastFrame.current=view;
  const now=useNow();

  // Vzhled: tmavý/světlý, barva a vzhled stránek – nové rozhraní i stránky v rámu mají stejné barvy.
  function pushLook(L=look){const r=document.documentElement,cs=getComputedStyle(r),vars={};for(const k of['c1','c2','c3','c4','c5','a1','a2','on-a'])vars[k]=cs.getPropertyValue('--'+k).trim();
    send({zpLook:{skin:L.skin,theme:L.theme,color:L.color==='blue'?'':L.color,vars}});}
  function setLook(p){const L={...look,...p};setLookState(L);try{localStorage.setItem(LOOK_KEY,JSON.stringify(L));}catch{}
    const r=document.documentElement;r.dataset.theme=L.theme;if(L.color==='blue')delete r.dataset.color;else r.dataset.color=L.color;
    document.querySelector('meta[name=theme-color]')?.setAttribute('content',L.theme==='light'?'#eef2fb':'#0b0a12');
    if(p.skin||p.theme)play('toggle');pushLook(L);}
  useEffect(()=>{setLook({});},[]);

  // Obsah začíná pod záhlavím a řádkem s nadpisem: jejich výška se měří, takže nic nepřekrývá.
  useLayoutEffect(()=>{const el=top.current;const f=()=>{const r=el.getBoundingClientRect(),d=document.documentElement.style;/* mezera mezi lištou záložek a rámem (i levým panelem) stejná jako nad lištou */const tb=el.querySelector('header nav')?.getBoundingClientRect();if(tb&&tb.width>0&&tb.top>0){const t=Math.round(tb.bottom+tb.top);d.setProperty('--frame-top',t+'px');d.setProperty('--rail-top',t+'px');}else{d.setProperty('--frame-top',Math.round(r.bottom+10)+'px');const hb=el.querySelector('header')?.getBoundingClientRect().bottom||r.bottom;d.setProperty('--rail-top',Math.round(hb+8)+'px');}};
    f();const ro=new ResizeObserver(f);ro.observe(el);return()=>ro.disconnect();},[]);

  // Zprávy z rámu: přepnutí záložky, režim soustředění, počty písní a verze.
  useEffect(()=>{const f=e=>{if(e.origin!==location.origin||!e.data)return;const d=e.data;
      if(d.zpReady){ready.current=true;prijem.deliver=()=>{if(prijem.song){const x=prijem.song;prijem.song=null;location.hash='songs';send({zpPrijem:x});}};prijem.deliver();pushLook(readLook());send({zpTop:4});const v=location.hash.slice(1);if(v&&v!=='settings')send({zpGo:v});else childView.current='home';/* start vždy na Domů – žádný přeskok na poslední záložku (a žádné pípnutí) */try{attachSounds(frame.current.contentDocument);}catch{}return;}
      if(d.zpInfo){setInfo(d.zpInfo);return;}
      if(typeof d.zpFocus==='boolean'){setFocus(d.zpFocus);return;}
      if(typeof d.zpCal==='boolean'){setCalOpen(d.zpCal);return;}
      // okno nad Nastavením: rám se ukáže až ve chvíli, kdy v něm okno opravdu je (jinak problikne stránka zpěvníku),
      // a po zavření se nejdřív schová rám a teprve potom rám vrátí stránku
      // okno v rámu: okolí (záhlaví, panel, lišta) je inert, Tab neuteče ven, fokus jde do okna; po zavření zpět na tlačítko
      if(d.zpModal===true){clearTimeout(peekT.current);setFmodal(true);if(location.hash==='#settings'){setPeek(true);send({zpPeek:true});}try{frame.current?.contentWindow?.focus();}catch{}return;}
      if(d.zpModal===false){setFmodal(false);setPeek(false);clearTimeout(peekT.current);peekT.current=setTimeout(()=>send({zpPeek:false}),120);
        const b=lastBtn.current;lastBtn.current=null;if(b&&b.isConnected)setTimeout(()=>{try{b.focus({preventScroll:true});}catch{}},0);return;}
      if(typeof d.zpSong==='boolean'){setSongBack(d.zpSong?(d.back||'← Zpět na seznam'):null);if(d.zpSong&&!history.state?.zpSong)history.pushState({zpSong:1},'',location.href);return;}
      if(typeof d.zpView==='string'){const v=d.zpView;childView.current=v;if(!ALL.some(i=>i.v===v)||location.hash==='#settings')return;if(v===location.hash.slice(1)||(!location.hash&&v==='home'))return;location.hash=v;}};
    addEventListener('message',f);return()=>removeEventListener('message',f);},[]);
  useEffect(()=>{setMore(false);if(!inFrame)return;// rámeček už ukazuje tuhle záložku (změnu poslal on) → neposílat zpět; porovnává se skutečná záložka, ne jednorázový příznak
    if(childView.current===view)return;if(ready.current){childView.current=view;send({zpGo:view});}try{frame.current?.contentWindow?.focus();}catch{}},[view]);
  useEffect(()=>{attachSounds(document);const t0=Date.now();const f=()=>{if(Date.now()-t0>2500)play('nav');};addEventListener('hashchange',f);return()=>removeEventListener('hashchange',f);},[]);
  // Klik na záložku, na které už jsme (třeba Skladby z otevřené písně): stránka v rámu se vrátí na začátek záložky.
  useEffect(()=>{const f=e=>{const a=e.target.closest?.('a[href^="#"]');if(!a)return;const v=a.getAttribute('href').slice(1)||'home';if(v===(location.hash.slice(1)||'home')&&v!=='settings')send({zpGo:v});};
    document.addEventListener('click',f);return()=>document.removeEventListener('click',f);},[]);
  // Klik kamkoli do rozhraní mimo okno (záhlaví, panel, okraje) zavře otevřené okno ve stránce – jako klik vedle okna.
  // tlačítka, která okno otevírají i zavírají ([data-toggle]), si ho řeší sama – klik vedle okna ho nezavře dřív, než ho tlačítko přepne
  useEffect(()=>{const f=e=>{if(e.target.closest?.('[aria-expanded][title],[data-toggle]'))return;send({zpCloseModals:1});};document.addEventListener('pointerdown',f);return()=>document.removeEventListener('pointerdown',f);},[]);
  // Akce z panelu a záhlaví: okna a hledání patří stránkám v rámu, z Nastavení se nejdřív vrátí na poslední stránku.
  // v Nastavení se okno (Verze, Data, Kalendář) ukáže přímo nad Nastavením – stránka zpěvníku zůstane skrytá a po zavření jsi pořád v Nastavení
  function act(m){if(m.theme){if(SINGLE.includes(look.skin))return;setLook({theme:look.theme==='dark'?'light':'dark'});if(inFrame)setTimeout(()=>{try{frame.current?.contentWindow?.focus();}catch{}},0);return;}
    if(m.zpOpen)lastBtn.current=document.activeElement&&document.activeElement!==document.body?document.activeElement:null;
    if(!inFrame&&m.zpOpen){send({...m,peek:1});return;}
    if(!inFrame)location.hash=lastFrame.current;send(m);}
  // přechod mezi Nastavením a stránkami (i gestem Zpět/Vpřed): otevřené okno zavřít, ať neuteče nad jinou záložku
  const firstIn=useRef(true);
  useEffect(()=>{if(firstIn.current){firstIn.current=false;return;}send({zpCloseModals:1});if(peek){setPeek(false);send({zpPeek:false});}},[inFrame]);
  useEffect(()=>setUp(false),[inFrame]);
  // Esc v rozhraní zavře okno v rámu
  useEffect(()=>{const f=e=>{if(e.key==='Escape'&&fmodal)send({zpCloseModals:1});};addEventListener('keydown',f);return()=>removeEventListener('keydown',f);},[fmodal]);
  // Tab nesmí z okna utéct do záhlaví a panelu: fokus získaný klávesnicí se vrátí do okna (myší jdou tlačítka dál použít – druhý klik okno zavře)
  useEffect(()=>{if(!fmodal)return;let ptr=false;const pd=()=>{ptr=true;setTimeout(()=>ptr=false,400);};
    const fi=e=>{if(ptr||e.target===frame.current)return;try{frame.current?.contentWindow?.focus();send({zpFocusModal:1});}catch{}};
    document.addEventListener('pointerdown',pd,true);document.addEventListener('focusin',fi);return()=>{document.removeEventListener('pointerdown',pd,true);document.removeEventListener('focusin',fi);};},[fmodal]);
  // gesto Zpět z otevřené písně: zpět na seznam (ne o záložku dřív)
  useEffect(()=>{const f=e=>{if(!e.state?.zpSong)send({zpBack:1});};addEventListener('popstate',f);return()=>removeEventListener('popstate',f);},[]);

  const date=now.toLocaleDateString('cs-CZ',{weekday:'long',day:'numeric',month:'long'}),time=now.toLocaleTimeString('cs-CZ',{hour:'2-digit',minute:'2-digit'});
  return <div className="relative h-dvh overflow-hidden" style={{'--frame-left':railOff?'12px':'84px'}}>
    <div className="app-glow" aria-hidden="true"/>{look.guitars!=="off"&&<Guitars/>}
    <div ref={top} inert={focus} className={`fixed inset-x-0 top-0 z-20 transition-opacity duration-300${focus?GONE:''}`}>
      {/* Záhlaví: logo, záložky s pilulkou, vpravo hodiny a kulatá tlačítka. Je neprůhledné a nic pod ním neroluje, takže nepotřebuje rozmazání. */}
      <header className="relative flex items-center gap-3 border-b border-line bg-head px-4 pb-2 pt-[max(.5rem,env(safe-area-inset-top))] lg:border-0 lg:bg-transparent lg:px-3 lg:pt-3">
        <span className="pointer-events-none absolute inset-y-0 left-0 w-[min(46vw,560px)] overflow-hidden" aria-hidden="true"><LogoDots/></span>
        <a href="#home" aria-label="Patisův zpěvník – domů" className="relative shrink-0 py-1 lg:w-[250px]"><span className="inline-block"><Logo className="h-[26px] sm:h-[34px]"/></span></a>
        {/* lišta záložek na počítači uprostřed rámu (stejná osa jako motto a obsah), na telefonu uprostřed záhlaví */}<div className="relative flex flex-1 justify-center lg:pointer-events-none lg:absolute lg:inset-y-0 lg:left-[calc(var(--frame-left)/2+50vw-6px)] lg:flex-none lg:-translate-x-1/2 lg:items-center lg:pt-1.5 lg:transition-[left] lg:duration-300"><span className="lg:pointer-events-auto"><Tabs view={view}/></span></div>
        <button type="button" onClick={()=>act({zpOpen:'cal'})} data-sound={calOpen?'close':'clock'} aria-expanded={calOpen} title={calOpen?'Zavřít kalendář':'Kalendář a poznámky'} className="relative lg:ml-auto flex shrink-0 items-center gap-2.5 rounded-full border border-line bg-field py-1 pl-4 pr-1 transition-colors hover:bg-track">
          <span className="hidden text-right leading-tight xl:block"><span className="block text-[11px] text-muted first-letter:uppercase">{date}</span>{info?.nd&&<span className="block text-[10px] text-dim">{info.nd}</span>}</span>
          <b className="text-lg font-medium tabular-nums">{time}</b><span className="grid h-8 w-8 place-items-center rounded-full bg-gradient-to-b from-a1 to-a2 on-a"><Ico n="cal" className="h-4 w-4"/></span></button>
        <span className="relative hidden lg:flex lg:gap-2"><Round icon="gear" label="Nastavení" href="#settings"/></span>
      </header>
    </div>
    {/* podpis PatiSoft 2026 vpravo dole – v pozadí za obsahem, mimo posuvník */}
    <span aria-hidden="true" className={`pointer-events-none fixed bottom-6 right-10 z-0 hidden rounded-full bg-accent/10 px-2.5 py-1 text-[10px] font-medium text-accent/70 transition-opacity duration-300 lg:block ${focus?'opacity-0':''}`}>PatiSoft 2026</span>
    <Rail hide={focus} off={railOff} act={act} theme={look.theme} ver={info?.ver} single={SINGLE.includes(look.skin)}/>
    {/* tlačítko uprostřed: schová panel (obsah se roztáhne) a zase ho vysune */}
    <button type="button" onClick={e=>{setRailOff(!railOff);if(e.detail>0)setTimeout(()=>{try{frame.current?.contentWindow?.focus();}catch{}},0);}} aria-label={railOff?'Ukázat panel':'Schovat panel'} title={railOff?'Ukázat panel':'Schovat panel'}
      className={`group fixed top-1/2 z-40 hidden h-[68px] w-[18px] -translate-y-1/2 text-muted transition-[left,color,opacity] duration-300 ease-[cubic-bezier(.22,1,.36,1)] hover:text-accent lg:block ${focus?GONE:''}`} style={{left:`calc(var(--frame-left) - 1px)`}}>
      {/* záliv v okraji rámu: okraj se kolem tlačítka plynule vtáhne dovnitř */}
      <svg className="absolute inset-0 h-full w-full overflow-visible" viewBox="0 0 18 68" aria-hidden="true">
        <path d="M1.5 0C1.5 7 4 10 9 10H12Q17 10 17 15V53Q17 58 12 58H9C4 58 1.5 61 1.5 68H0V0Z" fill="var(--bg)"/>
        <path d="M1.5 0C1.5 7 4 10 9 10H12Q17 10 17 15V53Q17 58 12 58H9C4 58 1.5 61 1.5 68" fill="none" stroke="var(--line)" strokeWidth="1"/>
      </svg>
      {/* šipka z písmene A (jako v PatiSoft English): otočí se až na konci jízdy panelu */}
      <span className="absolute left-[3px] top-1/2 grid h-[14px] w-[14px] -translate-y-1/2 place-items-center"><svg viewBox="0 0 24 24" aria-hidden="true" className="h-[13px] w-[13px]"
        style={{transform:`rotate(${railOff?90:-90}deg)`,transition:'transform 380ms cubic-bezier(.45,0,.35,1) 90ms'}}><path fill="currentColor" d="M1 19.5 1 20 6.2 20 6.2 19.8 12.5 9.2 13 9.3 16.7 15.4 16.7 15.8 16.4 16.2 11.2 16.2 10.5 16.5 10 17.3 10 18.8 10.2 19.3 10.7 19.9 10.7 20 21.7 20 21.8 19.8 22.3 19.4 22.8 18.9 22.9 18.9 22.9 17.2 22.7 17.1 14.3 4.1 14.3 3.9 11.1 3.9 10.7 4.7 1.2 19.5Z"/></svg></span></button>
    {/* Stránky zpěvníku – rám se načte jednou a zůstává, takže přepínání je okamžité a nic se neztratí. */}
    <main aria-hidden={!inFrame&&!peek} className={`fixed inset-x-0 ${inFrame?'':peek?'z-30':'invisible pointer-events-none'} ${focus?'inset-y-0':'top-[var(--frame-top)] bottom-[calc(62px+env(safe-area-inset-bottom))] lg:bottom-3 lg:left-[var(--frame-left)] transition-[left] duration-300 ease-[cubic-bezier(.22,1,.36,1)] lg:right-3'}`}>
      <div className={`flex h-full flex-col overflow-hidden ${focus||peek?'':'lg:rounded-[26px] lg:rounded-br-none lg:border lg:border-line'}`}>
        {/* název záložky nahoře v rámu */}
        {!focus&&!peek&&<AnimatePresence mode="wait" initial={false}><motion.h1 key={view} initial={{opacity:0,y:-6}} animate={{opacity:1,y:0}} exit={{opacity:0,y:6}} transition={{duration:.2,ease:EASE}}
          className="relative flex shrink-0 items-baseline gap-4 px-5 pb-1 pt-3 text-[17px] font-medium tracking-tight">{cur.label}
          {view==='home'&&<span className="motto pointer-events-none absolute inset-x-0 top-1/2 flex select-none justify-center"><img src={mottoImg} alt="Zahraj si písničky pro radost :)" className="h-[30px] w-auto"/></span>}
          {songBack&&(view==='songs'||view==='books')&&<button type="button" onClick={()=>send({zpBack:1})} className="text-[13px] font-bold text-muted transition-colors hover:text-ink focus-visible:text-ink">{songBack}</button>}</motion.h1></AnimatePresence>}
        <iframe ref={frame} title="Patisův zpěvník" src={frameSrc} allow="fullscreen; autoplay; microphone; encrypted-media" allowFullScreen className="zframe min-h-0 flex-1"/></div></main>
    {!inFrame&&<main ref={setMain} onScroll={e=>setUp(e.currentTarget.scrollTop>400)} inert={fmodal} className="fixed inset-x-0 bottom-[calc(62px+env(safe-area-inset-bottom))] top-[var(--frame-top)] overflow-y-auto lg:bottom-3 lg:left-[var(--frame-left)] transition-[left] duration-300 ease-[cubic-bezier(.22,1,.36,1)] lg:right-3">
      <div className="mx-auto max-w-[1180px] px-4 pb-10 pt-2 lg:px-6"><motion.div initial={{opacity:0,y:14}} animate={{opacity:1,y:0}} transition={{duration:.28,ease:EASE}}>
        <Settings look={look} setLook={setLook} send={act} info={info}/></motion.div></div></main>}
    {/* tlačítko Nahoru v Nastavení (stránky zpěvníku mají vlastní) */}
    <AnimatePresence>{!inFrame&&up&&<motion.button type="button" aria-label="Nahoru na začátek stránky" title="Nahoru" onClick={()=>mainEl?.scrollTo({top:0,behavior:'smooth'})}
      initial={{opacity:0,y:10}} animate={{opacity:.92,y:0}} exit={{opacity:0,y:10}} transition={{duration:.25}}
      className="fixed bottom-[calc(78px+env(safe-area-inset-bottom))] right-5 z-30 grid h-11 w-11 place-items-center rounded-full border border-line bg-field text-ink shadow-lg hover:text-accent lg:bottom-16 lg:right-8">
      <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M12 19V5M5 12l7-7 7 7"/></svg></motion.button>}</AnimatePresence>
    <nav inert={focus} className={`fixed inset-x-0 bottom-0 z-20 grid grid-cols-5 border-t border-line bg-head pb-[env(safe-area-inset-bottom)] transition-opacity duration-300 lg:hidden${focus?GONE:''}`} aria-label="Hlavní menu">
      {TABS.slice(0,4).map(i=>{const a=i.v===view;return <a key={i.v} href={'#'+i.v} aria-current={a?'page':undefined} className={`relative flex flex-col items-center gap-1 py-2.5 text-[11px] font-medium ${a?'text-accent':'text-muted'}`}>
        {a&&<motion.span layoutId="mob-pill" className="absolute inset-x-2 inset-y-1 rounded-2xl bg-accent/15" transition={{type:'spring',stiffness:420,damping:34}}/>}<Ico n={i.icon} className="relative h-6 w-6"/><span className="relative">{i.label}</span></a>;})}
      <button onClick={()=>setMore(true)} className={`flex flex-col items-center gap-1 py-2.5 text-[11px] font-medium ${['tuner','metro','settings'].includes(view)?'text-accent':'text-muted'}`}><Ico n="more"/>Více</button>
    </nav>
    <AnimatePresence>{more&&<motion.div className="fixed inset-0 z-40 flex items-end bg-black/60 lg:hidden" initial={{opacity:0}} animate={{opacity:1}} exit={{opacity:0}} onClick={()=>setMore(false)}>
      <motion.div role="dialog" aria-modal="true" aria-label="Další záložky" tabIndex={-1} ref={el=>el&&!el.contains(document.activeElement)&&el.focus({preventScroll:true})} onKeyDown={e=>{if(e.key==='Escape')setMore(false);}} className="max-h-[85dvh] w-full overflow-y-auto rounded-t-3xl border-t border-line bg-sheet p-4 pb-[max(2rem,env(safe-area-inset-bottom))]" initial={{y:'100%'}} animate={{y:0}} exit={{y:'100%'}} transition={{type:'spring',stiffness:320,damping:32}} onClick={e=>e.stopPropagation()}>
        <div className="mx-auto mb-3 h-1.5 w-12 rounded-full bg-track"/><div className="grid grid-cols-3 gap-2">
          {ALL.map(i=><a key={i.v} href={'#'+i.v} onClick={()=>setMore(false)} className={`flex flex-col items-center gap-2 rounded-2xl p-3 text-center text-xs font-medium ${i.v===view?'bg-accent/15 text-ink ring-1 ring-inset ring-accent/50':'bg-field'}`}><Ico n={i.icon} className="h-6 w-6 text-accent"/>{i.label}</a>)}
          {[['search','Hledat',{zpSearch:1}],['plus','Nová písnička',{zpNew:1}],['link','Z odkazu',{zpLink:1}],['data','Data a záloha',{zpOpen:'data'}],['cal','Kalendář',{zpOpen:'cal'}],['info',`Verze ${info?.ver||''}`,{zpOpen:'ver'}],[look.theme==='dark'?'sun':'moon',look.theme==='dark'?'Světlý vzhled':'Tmavý vzhled',{theme:1}]].map(([ic,l,m])=>
            <button key={l} onClick={()=>{setMore(false);act(m);}} className="flex flex-col items-center gap-2 rounded-2xl bg-field p-3 text-center text-xs font-medium"><Ico n={ic} className="h-6 w-6 text-accent"/>{l}</button>)}
        </div>
      </motion.div></motion.div>}</AnimatePresence>
  </div>;
}
