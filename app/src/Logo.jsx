import logo from './logo.svg?raw';
import dots from './dots.svg?raw';
// Logo Patisův zpěvník: lesklé P, název a otevřený rámeček (značka PatiSoft). Barva názvu a konce rámečku podle motivu.
export function Logo({className='h-8'}){
  return <span className={`plogo block ${className}`} role="img" aria-label="Patisův zpěvník" dangerouslySetInnerHTML={{__html:logo}}/>;
}
// Tečky za logem – jeden obrázek bez animace (nepřekresluje se).
export const LogoDots=()=><span className="zdots" aria-hidden="true" dangerouslySetInnerHTML={{__html:dots}}/>;
