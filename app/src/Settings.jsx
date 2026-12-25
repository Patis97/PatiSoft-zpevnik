import {useState} from 'react';
import {motion} from 'motion/react';
import {Ico} from './ui.jsx';
import {uiSound,play} from './uisound.js';

// Přepínač se zvýrazněním, které plynule přejede na zvolenou možnost.
function Choice({id,value,options,onChange}){
  // šipky přepínají volby (jako u běžné skupiny přepínačů)
  const key=e=>{const i=options.findIndex(o=>o.v===value);const d=e.key==='ArrowRight'||e.key==='ArrowDown'?1:e.key==='ArrowLeft'||e.key==='ArrowUp'?-1:0;if(!d)return;e.preventDefault();const el=e.currentTarget,n=options[(i+d+options.length)%options.length];onChange(n.v);setTimeout(()=>el?.querySelector('[aria-checked=true]')?.focus(),0);};
  return <div onKeyDown={key} className="inline-flex max-w-full flex-wrap rounded-xl border border-line bg-field p-1" role="radiogroup">{options.map(o=><button key={o.v} role="radio" aria-checked={value===o.v} onClick={()=>onChange(o.v)} className={`relative flex min-h-[44px] items-center gap-2 rounded-lg px-4 py-2 text-sm font-medium transition-colors duration-300 ${value===o.v?(o.v==='off'?'text-ink':'on-a'):'text-muted hover:text-ink'}`}>
    {value===o.v&&<motion.span layoutId={id} className={`absolute inset-0 rounded-lg ${o.v==='off'?'bg-track ring-1 ring-inset ring-line':'bg-gradient-to-b from-a1 to-a2 shadow-[0_6px_16px_rgb(var(--c2)/.35)]'}`} transition={{type:'spring',stiffness:380,damping:32}}/>}
    <span className="relative flex items-center gap-2">{o.icon&&<Ico n={o.icon} className="h-4 w-4"/>}{o.label}</span></button>)}</div>;
}
const Card=({icon,title,sub,children})=><section className="glass min-w-0 rounded-2xl p-4 lg:p-5"><h2 className="flex items-center gap-2.5 text-sm font-medium"><Ico n={icon} className="h-5 w-5 text-accent"/>{title}</h2><p className="mb-3 mt-1 text-[12.5px] text-muted">{sub}</p>{children}</section>;

export const COLORS=[['teal','Tyrkysová','51 187 207'],['blue','Modrá','59 130 246'],['orange','Oranžová','249 115 22'],['green','Neonově zelená','74 255 140'],['purple','Fialová','139 92 246'],['pink','Růžová','236 72 153']];
// Vzhled stránek zpěvníku (písně, seznamy, akordy). PatiSoft ladí s novým rozhraním, ostatní jsou původní a nové motivy.
// vzhledy, které mají jen jednu (pevnou) podobu – přepínač tmavý/světlý u nich nic nedělá
export const SINGLE=['podium','les','papir'];
export const SKINS=[
 {id:'patisoft',name:'PatiSoft',desc:'Tmavé sklo a barva podle motivu výše',c:['#0b0a12','#1c1a28','rgb(var(--c1))']},
 {id:'taborak',name:'Táborák a dřevo',desc:'Dřevo, papír a oheň',c:['#e9d6b6','#fffaf0','#e0661b']},
 {id:'puvodni',name:'Původní',desc:'Čistá bílá s červenou',c:['#f5f3f0','#ffffff','#d23a2a']},
 {id:'modern',name:'Moderní',desc:'Bílá, modrá, velké karty',c:['#f2f5f9','#ffffff','#2563eb']},
 {id:'barevny',name:'Barevný',desc:'Každá záložka má svou barvu',c:['#fff8f1','#ffffff','#8b5cf6']},
 {id:'podium',name:'Koncertní pódium',desc:'Noční modrá a zlatá světla',c:['#0f1a33','#17264b','#f5b942']},
 {id:'les',name:'Les',desc:'Tmavá zeleň a mech',c:['#0e1a14','#15261d','#8bc34a']},
 {id:'papir',name:'Papírový zpěvník',desc:'Linkovaná stránka a patkové písmo',c:['#efe6d2','#fbf6ea','#9a3b1f']},
];

export default function Settings({look,setLook,send,info}){
  const [uvod,setUvod]=useState(()=>{try{return localStorage.getItem('zp-uvod')==='vyp'?'off':'on';}catch{return 'on';}}),[snd,setSnd]=useState(uiSound.on?'on':'off'),[vol,setVol]=useState(uiSound.volume);
  const btn='flex min-h-[44px] items-center gap-2 rounded-xl border border-line px-4 py-2 text-sm font-medium text-muted transition-colors hover:bg-track hover:text-ink';
  return <div className="mx-auto min-w-0 max-w-[780px] overflow-x-hidden">
    <h1 className="text-xl font-medium tracking-tight">Nastavení</h1><p className="mb-5 mt-1 text-[13px] text-muted">Vzhled, zvuky a data zpěvníku na jednom místě.</p>
    <div className="grid min-w-0 grid-cols-[minmax(0,1fr)] gap-4">
      <Card icon={look.theme==='dark'?'moon':'sun'} title="Vzhled" sub="Tmavý nebo světlý režim. Platí pro celou aplikaci na tomto zařízení.">
        <div className={SINGLE.includes(look.skin)?'pointer-events-none opacity-40':''} aria-disabled={SINGLE.includes(look.skin)} inert={SINGLE.includes(look.skin)}><Choice id="set-theme" value={look.theme} onChange={v=>setLook({theme:v})} options={[{v:'dark',label:'Tmavý',icon:'moon'},{v:'light',label:'Světlý',icon:'sun'}]}/></div>
        {SINGLE.includes(look.skin)&&<p className="mt-2 text-[12.5px] text-muted">Vzhled stránek „{SKINS.find(x=>x.id===look.skin)?.name}“ má jen jednu podobu, tmavý a světlý režim na něj nepůsobí. Přepnout jde u vzhledů PatiSoft, Táborák, Původní, Moderní a Barevný.</p>}</Card>
      <Card icon="palette" title="Barevný motiv" sub="Barva zvýraznění, tlačítek a záře na pozadí.">
        <div className="flex flex-wrap gap-2" role="radiogroup">{COLORS.map(([k,cs,rgb])=><button key={k} role="radio" aria-checked={look.color===k} onClick={()=>setLook({color:k})} className={`relative flex min-h-[44px] items-center gap-2.5 rounded-xl border px-3.5 py-2 text-sm font-medium transition-colors duration-300 ${look.color===k?'border-transparent text-ink':'border-line text-muted hover:text-ink'}`}>
          {look.color===k&&<motion.span layoutId="set-color" className="absolute inset-0 rounded-xl bg-accent/15 ring-1 ring-inset ring-accent/60" transition={{type:'spring',stiffness:380,damping:32}}/>}
          <span className="relative h-4 w-4 rounded-full" style={{background:`rgb(${rgb})`,boxShadow:`0 0 12px rgb(${rgb}/.7)`}}/><span className="relative">{cs}</span></button>)}</div></Card>
      <Card icon="chords" title="Kytary v pozadí" sub="Nenápadné obrysy kytar (akustická, klasická, elektrická, ukulele, banjo) za obsahem.">
        <Choice id="set-guit" value={look.guitars||'on'} onChange={v=>setLook({guitars:v})} options={[{v:'on',label:'Zapnuto'},{v:'off',label:'Vypnuto'}]}/></Card>
      <Card icon="skin" title="Vzhled stránek" sub="Jak vypadají písně, seznamy a nástroje. PatiSoft ladí s novým rozhraním, ostatní motivy znáte z původní verze, Les a Papírový zpěvník jsou nové.">
        <div className="grid gap-2 sm:grid-cols-2" role="radiogroup">{SKINS.map(s=>{const on=look.skin===s.id;return <button key={s.id} role="radio" aria-checked={on} onClick={()=>setLook({skin:s.id})}
          className={`relative flex items-center gap-3 rounded-xl border p-2.5 text-left transition-colors duration-300 ${on?'border-transparent':'border-line hover:bg-track'}`}>
          {on&&<motion.span layoutId="set-skin" className="absolute inset-0 rounded-xl bg-accent/15 ring-1 ring-inset ring-accent/60" transition={{type:'spring',stiffness:380,damping:32}}/>}
          <span className="relative grid h-11 w-14 shrink-0 place-items-center overflow-hidden rounded-lg ring-1 ring-black/10" style={{background:s.c[0]}}><span className="h-6 w-9 rounded-md" style={{background:s.c[1],boxShadow:`inset 0 -3px 0 ${s.c[2]}`}}/></span>
          <span className="relative min-w-0"><b className="block text-sm">{s.name}</b><span className="block truncate text-xs text-muted">{s.desc}</span></span>
          {on&&<Ico n="check" className="relative ml-auto h-4 w-4 shrink-0 text-accent"/>}</button>;})}</div></Card>
      <Card icon="info" title="Úvodní animace" sub="Logo s raketou při otevření zpěvníku (jednou za otevření okna). Kliknutím nebo Esc se přeskočí.">
        <div className="flex flex-wrap items-center gap-3"><Choice id="set-uvod" value={uvod} onChange={v=>{setUvod(v);try{localStorage.setItem('zp-uvod',v==='on'?'':'vyp');}catch{}}} options={[{v:'on',label:'Zapnuto'},{v:'off',label:'Vypnuto'}]}/>
          <button className={btn} onClick={()=>window.zpUvod?.({verze:info?.ver})}>Přehrát úvod</button></div></Card>
      <Card icon="sound" title="Zvuky rozhraní" sub="Jemné zvuky při najetí, stisku a přepnutí záložky. Platí pro toto zařízení.">
        <Choice id="set-sound" value={snd} onChange={v=>{uiSound.on=v==='on';setSnd(v);if(v==='on')play('nav',true);}} options={[{v:'on',label:'Zapnuto'},{v:'off',label:'Vypnuto'}]}/>
        <div className={`mt-4 grid gap-3 transition-opacity duration-300 ${snd==='on'?'':'pointer-events-none opacity-40'}`}>
          <label className="flex items-center gap-3 text-sm font-semibold"><span className="w-20 shrink-0 text-muted">Hlasitost</span>
            <input type="range" min="0.1" max="1" step="0.05" value={vol} onChange={e=>{const v=+e.target.value;uiSound.volume=v;setVol(v);}} onPointerUp={()=>play('press',true)} className="w-full max-w-[260px] accent-a1"/></label>
          <div className="flex flex-wrap items-center gap-2"><span className="w-20 shrink-0 text-sm font-semibold text-muted">Vyzkoušet</span>
            {[['hover','Najetí'],['press','Stisk'],['nav','Záložka'],['clock','Hodiny'],['toggle','Přepínač']].map(([k,l])=><button key={k} type="button" onClick={()=>play(k,true)} className="min-h-[44px] rounded-lg border border-line px-3 py-1.5 text-xs font-medium text-muted transition-colors hover:bg-track hover:text-ink">{l}</button>)}</div>
        </div></Card>
      <Card icon="data" title="Data a záloha" sub="Písně, zpěvníky a nastavení zůstávají v tomto prohlížeči. Zálohu si můžeš stáhnout nebo dát na GitHub.">
        <div className="flex flex-wrap gap-2"><button className={btn} onClick={()=>send({zpOpen:'data'})}><Ico n="data" className="h-4 w-4"/>Otevřít data a zálohu</button></div></Card>
      <Card icon="info" title="O aplikaci" sub={`Patisův zpěvník – Písničky pro radost. Verze ${info?.ver||'…'}${info?.date?' z '+info.date:''}.`}>
        <div className="flex flex-wrap gap-2"><button className={btn} onClick={()=>send({zpOpen:'ver'})}><Ico n="info" className="h-4 w-4"/>Co je nového</button>
          <a className={btn} href="../index.html">Otevřít původní verzi</a></div></Card>
    </div></div>;
}
