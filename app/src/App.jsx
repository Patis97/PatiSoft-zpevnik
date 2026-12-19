import {useEffect,useLayoutEffect,useRef,useState} from 'react';
import {createPortal} from 'react-dom';
import {motion,AnimatePresence} from 'motion/react';
import {Ico,EASE} from './ui.jsx';
import {Logo,LogoDots} from './Logo.jsx';
import Settings from './Settings.jsx';
import {attachSounds,play} from './uisound.js';

// Záložky zpěvníku. Obrazovky zatím běží z původní verze v rámu (stejná data, stejné chování), Nastavení je nové.
const NAV=[
 {group:'Zpěvník',items:[{label:'Domů',icon:'home',v:'home'},{label:'Skladby',icon:'songs',v:'songs'},{label:'Zpěvníky',icon:'books',v:'books'}]},
 {group:'Nástroje',items:[{label:'Akordy',icon:'chords',v:'chords'},{label:'Ladička',icon:'tuner',v:'tuner'},{label:'Metronom',icon:'metro',v:'metro'}]},
];
const SET={label:'Nastavení',icon:'gear',v:'settings'},ALL=[...NAV.flatMap(g=>g.items),SET];
const GONE=' pointer-events-none opacity-0';
const LOOK_KEY='zp-look',readLook=()=>{let L={};try{L=JSON.parse(localStorage.getItem(LOOK_KEY)||'{}');}catch{}return {theme:L.theme||'dark',color:L.color||'blue',skin:L.skin||'patisoft'};};
const useHash=()=>{const [h,setH]=useState(location.hash.slice(1));useEffect(()=>{const f=()=>setH(location.hash.slice(1));addEventListener('hashchange',f);return()=>removeEventListener('hashchange',f);},[]);return h;};

// Levý panel: aktivní „pilulka“ – přední hrana doběhne rychle, zadní se dotáhne, při přesunu se natáhne.
function Rail({view,open,setOpen,hide,info,send}){
  const box=useRef(null),prev=useRef(null),[edge,setEdge]=useState(null);
  const measure=snap=>{const el=box.current?.querySelector('[aria-current=page]');if(!el){setEdge(null);return;}
    const t=el.offsetTop,b=box.current.clientHeight-(el.offsetTop+el.offsetHeight);setEdge(e=>e&&e.t===t&&e.b===b&&!e.snap===!snap?e:{t,b,snap,fwd:prev.current==null||t>=prev.current});prev.current=t;};
  useLayoutEffect(()=>measure(false),[view]);
  useEffect(()=>{let raf,end=performance.now()+420;const f=()=>{measure(true);if(performance.now()<end)raf=requestAnimationFrame(f);};raf=requestAnimationFrame(f);return()=>cancelAnimationFrame(raf);},[open]);
  const T='transition-all duration-300 ease-[cubic-bezier(.22,1,.36,1)]',lab=`whitespace-nowrap text-[13px] font-semibold ${T} ${open?'opacity-100':'pointer-events-none opacity-0'}`;
  const row='group relative flex h-10 w-full shrink-0 items-center gap-3 rounded-xl pl-[12.5px] transition-colors outline-none focus-visible:bg-track focus-visible:text-ink';
  // Popisek u zúženého panelu: pořád v dokumentu na vlastní vrstvě, jen se posouvá a zprůhledňuje (žádné pruhy).
  const [tip,setTip]=useState(null);
  const showTip=(el,kb)=>{if(open||!el||(kb&&!el.matches(':focus-visible'))){setTip(null);return;}const r=el.getBoundingClientRect(),a=el.closest('aside').getBoundingClientRect();setTip({l:el.getAttribute('aria-label'),x:a.right+8,y:r.top+r.height/2});};
  useEffect(()=>setTip(null),[open,view]);
  const num=v=>v==='songs'?info?.songs:v==='books'?info?.books:'';
  const setOn=view===SET.v;
  return <><aside inert={hide} onMouseOver={e=>showTip(e.target.closest('a,button'))} onMouseLeave={()=>setTip(null)} onFocus={e=>showTip(e.target.closest('a,button'),true)} onBlur={()=>setTip(null)} onClick={()=>setTip(null)}
    className={`glass fixed inset-y-3 left-3 z-30 hidden flex-col rounded-2xl px-2 pb-3 pt-2 lg:flex ${T} ${open?'w-[208px]':'w-[60px]'}${hide?GONE:''}`}>
    <nav ref={box} className="no-scrollbar relative flex w-full flex-1 flex-col gap-0.5 overflow-y-auto overflow-x-hidden" aria-label="Hlavní menu">
      {edge&&<motion.span className="pointer-events-none absolute inset-x-0 rounded-xl bg-accent/20 ring-1 ring-inset ring-accent/50" initial={false} animate={{top:edge.t,bottom:edge.b}}
        transition={edge.snap?{duration:0}:{top:{duration:edge.fwd?.55:.3,ease:EASE},bottom:{duration:edge.fwd?.3:.55,ease:EASE}}}/>}
      {NAV.map((g,gi)=><div key={g.group} className="contents"><div aria-hidden={!open} className={`relative shrink-0 overflow-hidden ${T} ${open?(gi?'h-9':'h-7'):(gi?'h-[13px]':'h-0')}`}>
          <span className={`absolute bottom-1.5 left-3 whitespace-nowrap text-[10px] font-bold uppercase tracking-[.14em] text-dim ${T} ${open?'opacity-100':'opacity-0'}`}>{g.group}</span>
          {gi>0&&<span className={`absolute left-[10px] top-1.5 h-px w-6 bg-line ${T} ${open?'opacity-0':'opacity-100'}`}/>}</div>
        {g.items.map(i=>{const active=i.v===view,n=num(i.v);return <a key={i.v} href={'#'+i.v} aria-current={active?'page':undefined} aria-label={i.label} className={`${row} ${active?'text-accent':'text-muted hover:text-ink'}`}>
          <Ico n={i.icon} className="h-[19px] w-[19px] shrink-0"/><span className={`${lab} ${active?'text-ink':''}`}>{i.label}</span>
          {n?<span className={`ml-auto mr-2 rounded-md bg-track px-1.5 text-[11px] font-bold tabular-nums text-muted ${T} ${open?'opacity-100':'opacity-0'}`}>{n}</span>:null}</a>;})}</div>)}
    </nav>
    <button onClick={()=>send({zpOpen:'data'})} aria-label="Data a záloha" className={`mt-2 ${row} text-muted hover:bg-track hover:text-ink`}><Ico n="data" className="h-[19px] w-[19px] shrink-0"/><span className={lab}>Data a záloha</span></button>
    <button onClick={()=>setOpen(!open)} aria-expanded={open} aria-label={open?'Zúžit panel':'Roztáhnout panel'} className={`${row} text-muted hover:bg-track hover:text-ink`}><Ico n="arrow" className={`h-[19px] w-[19px] shrink-0 ${T} ${open?'rotate-180':''}`}/><span className={lab}>Zúžit panel</span></button>
    <a href="#settings" aria-current={setOn?'page':undefined} aria-label={SET.label} className={`${row} ${setOn?'bg-accent/20 text-accent ring-1 ring-inset ring-accent/50':'text-muted hover:bg-track hover:text-ink'}`}><Ico n={SET.icon} className="h-[19px] w-[19px] shrink-0"/><span className={`${lab} ${setOn?'text-ink':''}`}>{SET.label}</span></a>
    <button onClick={()=>send({zpOpen:'ver'})} aria-label={`Verze ${info?.ver||''} – co je nového`} className={`mt-2 flex w-full flex-col overflow-hidden whitespace-nowrap rounded-lg py-1 text-dim transition-colors hover:text-ink ${open?'items-start pl-3':'items-center'}`}>
      <span className="text-[9px] font-bold uppercase tracking-[.18em]"><span className={`inline-block overflow-hidden align-bottom ${T} ${open?'max-w-[110px] opacity-100':'max-w-0 opacity-0'}`}>PatiSoft&nbsp;</span>2026</span>
      <span className="mt-1 text-[10px] font-semibold tabular-nums"><span className={`inline-block overflow-hidden align-bottom ${T} ${open?'max-w-[110px] opacity-100':'max-w-0 opacity-0'}`}>Verze&nbsp;</span>{info?.ver||''}</span></button>
  </aside>
  {createPortal(<span role="tooltip" aria-hidden={!(tip&&!hide)} style={{transform:`translate3d(${tip?.x??-999}px,${tip?.y??-999}px,0) translateY(-50%)`,opacity:tip&&!hide?1:0,willChange:'transform,opacity',transition:'opacity .15s'}}
    className="pointer-events-none fixed left-0 top-0 z-50 whitespace-nowrap rounded-lg border border-line bg-sheet px-2.5 py-1.5 text-xs font-semibold text-ink shadow-md">{tip?.l||''}</span>,document.body)}</>;
}

// Hodiny, datum a svátek v záhlaví; tlačítko otevře kalendář s poznámkami.
function Clock({nd,send}){
  const [now,setNow]=useState(new Date());useEffect(()=>{const i=setInterval(()=>setNow(new Date()),1000);return()=>clearInterval(i);},[]);
  const d=now.toLocaleDateString('cs-CZ',{weekday:'long',day:'numeric',month:'long'});
  return <button onClick={()=>send({zpOpen:'cal'})} data-sound="clock" title="Kalendář a poznámky" className="flex shrink-0 items-center gap-3 rounded-xl px-2 py-1 text-right transition-colors hover:bg-track">
    <span className="hidden flex-col leading-tight md:flex"><span className="text-xs font-semibold text-muted first-letter:uppercase">{d}</span>{nd&&<span className="text-[11px] text-dim">{nd}</span>}</span>
    <b className="text-xl font-bold sm:text-2xl tabular-nums tracking-tight">{now.toLocaleTimeString('cs-CZ',{hour:'2-digit',minute:'2-digit'})}</b>
    <Ico n="cal" className="hidden h-5 w-5 text-accent sm:block"/></button>;
}

export default function App(){
  const [look,setLookState]=useState(readLook);
  const [open,setOpenState]=useState(()=>{try{return localStorage.getItem('zp-rail')==='open';}catch{return false;}});
  function setOpen(o){setOpenState(o);try{localStorage.setItem('zp-rail',o?'open':'');}catch{}}
  const frame=useRef(null),head=useRef(null),ready=useRef(false),fromChild=useRef(false),lastFrame=useRef('home');
  const [info,setInfo]=useState(null),[focus,setFocus]=useState(false),[more,setMore]=useState(false);
  const send=msg=>{try{frame.current?.contentWindow?.postMessage(msg,location.origin);}catch{}};
  const hash=useHash(),cur=ALL.find(i=>i.v===hash)||ALL[0],view=cur.v,inFrame=view!=='settings';
  if(inFrame)lastFrame.current=view;

  // Vzhled: tmavý/světlý, barva a vzhled stránek – nové rozhraní i stránky v rámu mají stejné barvy.
  function pushLook(L=look){const r=document.documentElement,cs=getComputedStyle(r),vars={};for(const k of['c1','c2','c3','c4','c5','a1','a2'])vars[k]=cs.getPropertyValue('--'+k).trim();
    send({zpLook:{skin:L.skin,theme:L.theme,color:L.color==='blue'?'':L.color,vars}});}
  function setLook(p){const L={...look,...p};setLookState(L);try{localStorage.setItem(LOOK_KEY,JSON.stringify(L));}catch{}
    const r=document.documentElement;r.dataset.theme=L.theme;if(L.color==='blue')delete r.dataset.color;else r.dataset.color=L.color;
    document.querySelector('meta[name=theme-color]')?.setAttribute('content',L.theme==='light'?'#eef2fb':'#03070c');
    if(p.skin||p.theme)play('toggle');pushLook(L);}
  useEffect(()=>{setLook({});},[]);

  // Výška záhlaví → stránky v rámu začínají pod ním.
  function syncTop(){const r=head.current?.getBoundingClientRect(),f=frame.current?.getBoundingClientRect();if(r&&f)send({zpTop:Math.max(12,Math.round(r.bottom-f.top+14))});}
  useEffect(()=>{addEventListener('resize',syncTop);return()=>removeEventListener('resize',syncTop);},[]);
  useEffect(()=>{syncTop();},[focus,open]);

  // Zprávy z rámu: přepnutí záložky, režim soustředění, počty písní a verze.
  useEffect(()=>{const f=e=>{if(e.origin!==location.origin||!e.data)return;const d=e.data;
      if(d.zpReady){ready.current=true;pushLook(readLook());syncTop();const v=location.hash.slice(1);if(v&&v!=='settings')send({zpGo:v});else if(!v&&d.view&&d.view!=='home'&&ALL.some(i=>i.v===d.view)){fromChild.current=true;location.replace('#'+d.view);}try{attachSounds(frame.current.contentDocument);}catch{}return;}
      if(d.zpInfo){setInfo(d.zpInfo);return;}
      if(typeof d.zpFocus==='boolean'){setFocus(d.zpFocus);return;}
      if(typeof d.zpView==='string'){const v=d.zpView;if(!ALL.some(i=>i.v===v)||location.hash==='#settings')return;if(v===location.hash.slice(1)||(!location.hash&&v==='home'))return;fromChild.current=true;location.hash=v;}};
    addEventListener('message',f);return()=>removeEventListener('message',f);},[]);
  useEffect(()=>{setMore(false);if(!inFrame)return;if(fromChild.current){fromChild.current=false;return;}if(ready.current)send({zpGo:view});try{frame.current?.contentWindow?.focus();}catch{}},[view]);
  useEffect(()=>{attachSounds(document);const f=()=>play('nav');addEventListener('hashchange',f);return()=>removeEventListener('hashchange',f);},[]);
  // Klik na záložku, na které už jsme (třeba Skladby z otevřené písně): stránka v rámu se vrátí na začátek záložky.
  useEffect(()=>{const f=e=>{const a=e.target.closest?.('a[href^="#"]');if(!a)return;const v=a.getAttribute('href').slice(1)||'home';if(v===(location.hash.slice(1)||'home')&&v!=='settings')send({zpGo:v});};
    document.addEventListener('click',f);return()=>document.removeEventListener('click',f);},[]);
  // Okna (data, kalendář, verze) patří stránkám v rámu: z Nastavení se nejdřív vrátí na poslední stránku.
  function openInFrame(m){if(!inFrame)location.hash=lastFrame.current;send(m);}

  return <div className="relative h-dvh overflow-hidden" style={{'--rail':open?'232px':'84px'}}>
    <div className="app-glow" aria-hidden="true"/>
    <Rail view={view} open={open} setOpen={setOpen} hide={focus} info={info} send={openInFrame}/>
    <header ref={head} inert={focus} className={`glass fixed inset-x-0 top-0 z-20 flex items-center gap-4 rounded-none border-x-0 border-t-0 px-4 py-2 pt-[max(.5rem,env(safe-area-inset-top))] transition-[left,opacity] duration-300 ease-out lg:left-[var(--rail)] lg:right-5 lg:top-3 lg:rounded-2xl lg:border lg:pt-2${focus?GONE:''}`}>
      <span className="pointer-events-none absolute inset-y-0 left-0 w-[460px] overflow-hidden rounded-l-[inherit]" aria-hidden="true"><LogoDots/></span>
      <a href="#home" aria-label="Patisův zpěvník – domů" className="relative shrink-0 py-1"><Logo className="h-[22px] sm:h-7 lg:h-8"/></a>
      {view!=='home'&&<><span className="relative hidden h-7 w-px shrink-0 bg-line sm:block"/><AnimatePresence mode="wait"><motion.h1 key={view} initial={{opacity:0,y:6}} animate={{opacity:1,y:0}} exit={{opacity:0,y:-6}} transition={{duration:.22,ease:EASE}} className="relative hidden shrink-0 text-lg font-bold tracking-tight sm:block">{cur.label}</motion.h1></AnimatePresence></>}
      <button onClick={()=>setLook({theme:look.theme==='dark'?'light':'dark'})} aria-label={look.theme==='dark'?'Přepnout na světlý vzhled':'Přepnout na tmavý vzhled'} title={look.theme==='dark'?'Světlý vzhled':'Tmavý vzhled'} className="relative ml-auto hidden h-9 w-9 sm:grid shrink-0 place-items-center rounded-xl border border-line text-muted transition-colors hover:bg-track hover:text-ink"><Ico n={look.theme==='dark'?'sun':'moon'} className="h-[18px] w-[18px]"/></button>
      <span className="ml-auto sm:hidden"/><Clock nd={info?.nd} send={openInFrame}/>
    </header>
    {/* Stránky zpěvníku – rám se načte jednou a zůstává, takže přepínání je okamžité a nic se neztratí. */}
    <main aria-hidden={!inFrame} className={`fixed inset-x-0 top-0 ${inFrame?'':'invisible pointer-events-none'} ${focus?'bottom-0':'bottom-[calc(62px+env(safe-area-inset-bottom))] lg:bottom-0 lg:left-[var(--rail)] lg:top-3'} transition-[left] duration-300 ease-out`}>
      <iframe ref={frame} title="Patisův zpěvník" src="../index.html?embed" allow="fullscreen; autoplay; microphone; encrypted-media" allowFullScreen className="zframe"/></main>
    {!inFrame&&<main className="fixed inset-0 overflow-y-auto transition-[left] duration-300 ease-out lg:left-[var(--rail)] lg:top-3">
      <div className="mx-auto max-w-[1180px] px-4 pb-28 pt-[84px] lg:px-6 lg:pb-10 lg:pt-[92px]"><motion.div key={view} initial={{opacity:0,y:14}} animate={{opacity:1,y:0}} transition={{duration:.28,ease:EASE}}>
        <Settings look={look} setLook={setLook} send={openInFrame} info={info}/></motion.div></div></main>}
    <nav inert={focus} className={`fixed inset-x-0 bottom-0 z-20 grid grid-cols-5 border-t border-line bg-head pb-[env(safe-area-inset-bottom)] backdrop-blur-xl transition-opacity duration-300 lg:hidden${focus?GONE:''}`} aria-label="Hlavní menu">
      {[ALL[0],ALL[1],ALL[2],ALL[3]].map(i=>{const a=i.v===view;return <a key={i.v} href={'#'+i.v} aria-current={a?'page':undefined} className={`relative flex flex-col items-center gap-1 py-2.5 text-[11px] font-semibold ${a?'text-accent':'text-muted'}`}>
        {a&&<motion.span layoutId="mob-pill" className="absolute inset-x-2 inset-y-1 rounded-xl bg-accent/15" transition={{type:'spring',stiffness:420,damping:34}}/>}<Ico n={i.icon} className="relative h-6 w-6"/><span className="relative">{i.label}</span></a>;})}
      <button onClick={()=>setMore(true)} className={`flex flex-col items-center gap-1 py-2.5 text-[11px] font-semibold ${['tuner','metro','settings'].includes(view)?'text-accent':'text-muted'}`}><Ico n="more"/>Více</button>
    </nav>
    <AnimatePresence>{more&&<motion.div className="fixed inset-0 z-40 flex items-end bg-black/60 lg:hidden" initial={{opacity:0}} animate={{opacity:1}} exit={{opacity:0}} onClick={()=>setMore(false)}>
      <motion.div role="dialog" aria-label="Další záložky" className="w-full rounded-t-3xl border-t border-line bg-sheet p-4 pb-[max(2rem,env(safe-area-inset-bottom))]" initial={{y:'100%'}} animate={{y:0}} exit={{y:'100%'}} transition={{type:'spring',stiffness:320,damping:32}} onClick={e=>e.stopPropagation()}>
        <div className="mx-auto mb-3 h-1.5 w-12 rounded-full bg-track"/><div className="grid grid-cols-3 gap-2">
          {ALL.map(i=><a key={i.v} href={'#'+i.v} onClick={()=>setMore(false)} className={`flex flex-col items-center gap-2 rounded-2xl p-3 text-center text-xs font-semibold ${i.v===view?'bg-accent/15 text-ink ring-1 ring-inset ring-accent/50':'bg-field'}`}><Ico n={i.icon} className="h-6 w-6 text-accent"/>{i.label}</a>)}
          <button onClick={()=>{setMore(false);openInFrame({zpOpen:'data'});}} className="flex flex-col items-center gap-2 rounded-2xl bg-field p-3 text-center text-xs font-semibold"><Ico n="data" className="h-6 w-6 text-accent"/>Data a záloha</button>
          <button onClick={()=>{setMore(false);openInFrame({zpOpen:'ver'});}} className="flex flex-col items-center gap-2 rounded-2xl bg-field p-3 text-center text-xs font-semibold"><Ico n="info" className="h-6 w-6 text-accent"/>Verze {info?.ver||''}</button>
        </div>
      </motion.div></motion.div>}</AnimatePresence>
  </div>;
}
