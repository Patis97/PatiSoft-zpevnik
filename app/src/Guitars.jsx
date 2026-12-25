// Nenápadné pozadí: obrysy různých kytar (akustická, klasická, elektrická, ukulele, banjo) jen čarami s detaily.
// Jeden statický obrázek na vlastní vrstvě – nic se nepřekresluje ani neanimuje.
const strings=(n,x1,x2,y1,bx1,bx2,y2)=>Array.from({length:n},(_,i)=>{const t=n>1?i/(n-1):.5;return <line key={i} x1={x1+(x2-x1)*t} y1={y1} x2={bx1+(bx2-bx1)*t} y2={y2} strokeWidth=".6"/>;});
const frets=(x,w,y0,y1,n)=>{const out=[];let y=y0,d=(y1-y0)/6.3;for(let i=0;i<n&&y<y1;i++){y+=d;d*=.944;out.push(<line key={i} x1={x} x2={x+w} y1={y} y2={y}/>);}return out;};
const ACOUSTIC='M120 300C165 300 205 320 205 365C205 400 180 415 180 440C180 465 230 480 230 535C230 595 180 620 120 620C60 620 10 595 10 535C10 480 60 465 60 440C60 415 35 400 35 365C35 320 75 300 120 300Z';
const CLASSIC='M120 310C160 310 195 328 195 368C195 400 172 415 172 440C172 466 218 480 218 535C218 592 172 616 120 616C68 616 22 592 22 535C22 480 68 466 68 440C68 415 45 400 45 368C45 328 80 310 120 310Z';

function Acoustic(){return <g>
  <path d={ACOUSTIC}/><circle cx="120" cy="410" r="30"/><circle cx="120" cy="410" r="37" strokeDasharray="2 3"/>
  <path d="M152 430C175 440 185 470 170 490C160 500 145 492 142 478Z"/>
  <rect x="84" y="532" width="72" height="14" rx="6"/><line x1="96" y1="538" x2="144" y2="538"/>
  <rect x="104" y="60" width="32" height="244"/>{frets(104,32,60,300,18)}
  {[150,186,222].map(y=><circle key={y} cx="120" cy={y} r="2"/>)}
  <path d="M102 60L96 10Q120 0 144 10L138 60Z"/>{[18,32,46].map(y=><g key={y}><circle cx="88" cy={y} r="5"/><circle cx="152" cy={y} r="5"/></g>)}
  {strings(6,109,131,60,100,140,538)}</g>;}

function Classical(){return <g>
  <path d={CLASSIC}/><circle cx="120" cy="415" r="28"/><circle cx="120" cy="415" r="33"/><circle cx="120" cy="415" r="38"/>
  <rect x="80" y="530" width="80" height="16" rx="3"/><rect x="100" y="534" width="40" height="5"/>
  <rect x="101" y="60" width="38" height="252"/>{frets(101,38,60,310,12)}
  <path d="M100 60L98 2H142L140 60Z"/><rect x="108" y="10" width="8" height="40" rx="4"/><rect x="124" y="10" width="8" height="40" rx="4"/>
  {[18,30,42].map(y=><g key={y}><circle cx="90" cy={y} r="4"/><circle cx="150" cy={y} r="4"/></g>)}
  {strings(6,106,134,60,102,138,536)}</g>;}

function Electric(){return <g>
  <path d="M96 362C90 332 72 300 56 318C40 338 50 380 40 410C25 450 2 482 10 540C20 600 70 624 120 622C176 620 226 600 230 545C236 490 206 466 196 430C188 400 200 360 186 340C172 324 156 344 146 364Z"/>
  <path d="M60 470C80 450 92 420 98 395L142 395C150 430 170 450 188 480C196 520 180 560 150 570L92 570C62 560 48 520 60 470Z"/>
  {[430,480,525].map(y=><g key={y}><rect x="92" y={y} width="56" height="16" rx="4"/>{[0,1,2,3,4,5].map(i=><circle key={i} cx={100+i*8} cy={y+8} r="1.6"/>)}</g>)}
  <rect x="90" y="556" width="60" height="12" rx="2"/>{[[186,560],[196,588],[172,600]].map(([x,y])=><circle key={x} cx={x} cy={y} r="7"/>)}
  <path d="M206 520l14 -10" strokeLinecap="round"/>
  <rect x="106" y="60" width="28" height="305"/>{frets(106,28,60,360,21)}
  <path d="M106 60L104 30C104 10 126 0 152 4C168 6 170 18 160 24L134 40L134 60Z"/>{[10,16,22,28,34,40].map((y,i)=><circle key={y} cx={156-i*4} cy={y} r="3.2"/>)}
  {strings(6,109,131,60,96,144,562)}</g>;}

function Ukulele(){return <g>
  <path d={ACOUSTIC} transform="translate(54 200) scale(.55)"/><circle cx="120" cy="425" r="18"/>
  <rect x="98" y="485" width="44" height="10" rx="4"/>
  <rect x="108" y="250" width="24" height="122"/>{frets(108,24,250,368,12)}
  <path d="M106 250L102 212Q120 204 138 212L134 250Z"/>{[222,238].map(y=><g key={y}><circle cx="96" cy={y} r="4"/><circle cx="144" cy={y} r="4"/></g>)}
  {strings(4,112,128,250,106,134,490)}</g>;}

function Banjo(){return <g>
  <circle cx="120" cy="500" r="110"/><circle cx="120" cy="500" r="96"/>
  {Array.from({length:24},(_,i)=>{const a=i/24*Math.PI*2;return <line key={i} x1={120+Math.cos(a)*96} y1={500+Math.sin(a)*96} x2={120+Math.cos(a)*110} y2={500+Math.sin(a)*110}/>;})}
  <path d="M104 560L136 560L132 578L108 578Z"/><path d="M108 596L120 606L132 596" />
  <rect x="106" y="60" width="28" height="332"/>{frets(106,28,60,388,22)}
  <path d="M106 60L100 14Q120 2 140 14L134 60Z"/>{[22,40].map(y=><g key={y}><circle cx="90" cy={y} r="5"/><circle cx="150" cy={y} r="5"/></g>)}<circle cx="146" cy="180" r="4"/>
  {strings(5,110,130,60,106,134,566)}</g>;}

// rozmístění po ploše: [druh, x, y, měřítko, otočení]
const PLACE=[[Acoustic,40,120,1.05,-18],[Electric,1270,40,1,16],[Classical,640,520,.95,-8],[Ukulele,1000,600,1.1,24],[Banjo,330,640,.9,12],
  [Electric,180,-380,.8,-150],[Acoustic,1460,560,.85,-28],[Classical,860,-160,.75,172],[Ukulele,520,40,.75,-35]];
export default function Guitars(){
  return <svg aria-hidden="true" className="guitars" viewBox="0 0 1600 1000" preserveAspectRatio="xMidYMid slice" fill="none" stroke="currentColor" strokeWidth="1.4" strokeLinejoin="round">
    {PLACE.map(([C,x,y,s,r],i)=><g key={i} transform={`translate(${x} ${y}) rotate(${r} 120 320) scale(${s})`}><C/></g>)}
  </svg>;
}
