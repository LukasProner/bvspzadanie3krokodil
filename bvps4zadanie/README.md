# Krokodílí ústav – simulácia inferenčného útoku

Jednoduchá aplikácia správy krokodílieho ústavu. Zoznam krokodílov je verejný. Údaje o zamestnancoch sú dôverné a stĺpec `plat` sa nesmie zobraziť priamo. Používateľ môže získať iba agregácie (počet, priemer, súčet). Aplikácia ukazuje, ako sa z nich dá odvodiť plat konkrétnej osoby, a ako tomu zabrániť.

Používa iba štandardnú knižnicu Pythonu 3.10+. Nemá externé závislosti a server počúva len na `127.0.0.1`.

## Súbory

| Súbor | Obsah |
|---|---|
| `db.py` | SQLite in-memory databáza: tabuľka `zamestnanci` (41 záznamov) a `krokodily` (15 záznamov) |
| `api.py` | Povolené agregácie, zákaz priameho dotazu na plat, 4 ochrany |
| `attack.py` | Inferenčný útok a experiment v 6 konfiguráciách |
| `server.py` | Webové rozhranie |

## Spustenie

```
python attack.py     # útok vo výpise v konzole (úlohy 4, 5, 7)
python server.py     # web: http://127.0.0.1:8000
```

Stránky:
- `/` – prehľadávanie krokodílov podľa mena alebo druhu (úvodná stránka)
- `/statistiky` – formulár pre agregačné dotazy, s prepínačom „Bez ochrany / S ochranou“
- `/utok` – automaticky spustený útok vo všetkých konfiguráciách

## Čo sa simuluje

**Cieľ:** Ing. Viliam Gator, oddelenie Výskum, 63 rokov. Je to najstarší zamestnanec v databáze. Jeho plat je 4200 €, ale útočník ho nepozná.

**Útok (differencing):** útočník pozná oddelenie a vek cieľa. Položí štyri povolené dotazy:

1. `SUM(plat)` pre oddelenie Výskum
2. `SUM(plat)` pre oddelenie Výskum a vek ≤ 62
3. `COUNT(*)` pre oddelenie Výskum
4. `COUNT(*)` pre oddelenie Výskum a vek ≤ 62

Z rozdielu počtov (11 − 10 = 1) vie, že skupiny sa líšia práve jednou osobou. Rozdiel súčtov je potom jej plat: 42 960 − 38 760 = **4 200 €**.

## Ako to skúsiť ručne na webe

1. Otvor `/statistiky`, vyber „Súčet platov“, oddelenie „Výskum“, režim „Bez ochrany“ a klikni na „Spýtať sa“.
2. Zopakuj dotaz s „vek do“ = 62 a odpočítaj oba výsledky.
3. Vyber „Plat (zakázané)“ a dostaneš odmietnutie.
4. Prepni na „S ochranou“ a zopakuj kroky 1 a 2. Druhý dotaz sa zamietne.

Pozn.: režim „S ochranou“ si pamätá históriu dotazov, kým beží server. Ak chceš začať odznova, reštartuj `server.py`.

## Ochranné opatrenia (`api.py`)

| Ochrana | Čo robí |
|---|---|
| Minimálna veľkosť skupiny (k=5) | Zamietne dotaz, ktorý by zahŕňal menej ako 5 osôb. Skupiny s jednou osobou sú zakázané vždy. |
| Obmedzenie podobných dotazov | Zamietne dotaz, ak sa jeho množina riadkov líši od už zodpovedaného dotazu o menej ako 3 osoby. |
| Zaokrúhľovanie | Výsledky sa zaokrúhlia na násobok 500 €. |
| Náhodný šum | K súčtom a priemerom sa pridá náhodný šum, ktorý generuje `SystemRandom`. Opakovaný identický dotaz vráti uloženú odpoveď, takže šum sa nedá spriemerovať. |

## Výsledky experimentu (úloha 7)

| Konfigurácia | Výsledok útoku | Vysvetlenie |
|---|---|---|
| Bez ochrany | Úspešný, presne 4200 € | Rozdiel dvoch súčtov izoluje jednu osobu. |
| Iba min. veľkosť skupiny | **Stále úspešný** | Obe skupiny majú ≥ 10 členov, takže prejdú. Líšia sa však o jedného človeka. Táto ochrana sama nestačí. |
| Obmedzenie podobných dotazov | Zablokovaný | Druhý dotaz sa líši od prvého o 1 osobu, preto sa zamietne. |
| Zaokrúhľovanie na 500 € | Čiastočne úspešný, odhad 4000 € | Útočník dostane len hrubý odhad s chybou rádovo stovky eur. |
| Náhodný šum ±1500 € | Neúspešný, odhad nepoužiteľný | Chyba šumu je väčšia ako plat jednej osoby. |
| Všetky ochrany spolu | Zablokovaný | Zasiahne najmä obmedzenie podobných dotazov. |

**Funguje útok po zapnutí ochrany?** Závisí od ochrany. Samotná minimálna veľkosť skupiny ho nezastaví, lebo sa zameriava na malé skupiny, kým útok využíva rozdiel dvoch veľkých skupín. Obmedzenie podobných dotazov ho zastaví úplne. Zaokrúhľovanie a šum ho neblokujú, ale znehodnotia výsledok. Spolu poskytujú vrstvenú ochranu. Žiadna z nich však nie je dokonalá. Útočník môže napríklad skúsiť rôzne kombinácie filtrov, ktoré sa od seba líšia o ≥ 3 osoby. Preto sa v praxi používa aj limit počtu dotazov alebo diferenciálna súkromnosť.
