import logo from './logo.svg?raw';
import dots from './dots.svg?raw';
// Logo Patisův zpěvník (barevné P s leskem) a pod ním vpravo malý podpis PATISOFT 2026.
export function Logo({className='h-8'}){
  return <span className="relative flex flex-col items-end">
    <span className={`plogo block ${className}`} dangerouslySetInnerHTML={{__html:logo}}/>
    <span className="mt-1 text-[8.5px] font-bold uppercase leading-none tracking-[.3em] text-[color:var(--logo-studio)]">PatiSoft 2026</span>
  </span>;
}
// Tečky za logem – jeden obrázek bez animace (nepřekresluje se).
export const LogoDots=()=><span className="zdots" aria-hidden="true" dangerouslySetInnerHTML={{__html:dots}}/>;
