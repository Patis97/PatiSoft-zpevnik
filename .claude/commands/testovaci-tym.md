---
description: Spustí testovací tým zpěvníku (celý tým, rychle, nebo jen vyjmenované agenty) a ukáže souhrn.
argument-hint: "[celý tým | rychle | jména agentů]"
---
# Testovací tým zpěvníku

Zadání: $ARGUMENTS (prázdné = celý tým)

1. Vytvoř složku `tester/vysledky/tym/<datum_čas>/` (např. `date +%Y-%m-%d_%H-%M`) a každému agentovi dej celou cestu a jméno jeho souboru (`tester.md`, `reviewer.md`, `muzikant.md`, `novacek.md`, `mobil.md`, `zlobil.md`, `pristupnost.md`, `designer.md`, `SOUHRN.md` pro produkťáka).
2. **Celý tým** = všichni: tester, reviewer, muzikant, uzivatel-novacek, uzivatel-mobil, uzivatel-zlobil, pristupnost, designer, produktak. **Rychle** = tester s `--rychle`, uzivatel-novacek a reviewer jen na poslední změny (`git log -5`). Nebo jen ti, které uživatel vyjmenuje.
3. Nejdřív tester a zároveň nejvýš reviewer a muzikant (nezatěžují prohlížeč a nezkreslí měření plynulosti). Ostatní až potom, nejvýš tři najednou. Designér dostane cestu ke galerii robota (`tester/vysledky/<běh>/galerie/`) a k `report.json` (cestu najdi ve zprávě testera nebo jako nejnovější `tester/vysledky/*/report.json`).
   Agenty volej jménem (subagent_type = jméno souboru v `.claude/agents/`). Pokud jménem nejdou zavolat, spusť obecného agenta a dej mu celý text jeho souboru z `.claude/agents/`.
4. Průběžně uživateli jednou větou oznam, kdo skončil a kolik našel.
5. Nakonec produkťák (dostane složku týmu a cestu k `report.json`). Když některý agent selhal, napiš to, nevymýšlej jeho výsledky.
6. Zavři prohlížeče, které po agentech zůstaly: pro každý `tester/vysledky/ovladac/*.json` zavolej `python3 tester/ovladac.py @<jméno> stop`, pak `pkill -f "ovladac.py --server"` a `pkill -f chrome-headless` jen pokud ještě něco běží.
7. Doplň do `tester/FUNKCE.md` ke každé funkci sloupec výsledek: funguje / chyba (číslo nálezu) / neověřeno a proč. Podklad: `tester/funkce.py` (`funkce.json`) a zprávy agentů. Co zůstalo bez testu, ještě vyzkoušej ovladačem.
8. Ukaž uživateli celý souhrn (SOUHRN.md) a počty: kolik funkcí celkem, kolik funguje, kolik má chybu a kolik zůstalo neověřených.

Pak počkej. Opravuje se až na pokyn „oprav vše“ nebo vybraná čísla – opravuje hlavní chat, agenti nikdy. Po opravách znovu pusť robota a řekni, co se ověřilo a co ne. Změny se ukládají místně, na GitHub až na „pošli merge“.
