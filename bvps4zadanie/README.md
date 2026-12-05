# Krokodili ustav – simulacia inferencneho utoku

Jednoducha aplikacia spravy krokodilieho ustavu. Zoznam krokodilov je verejny. Udaje o zamestnancoch su doverne a stlpec `plat` sa nesmie zobrazit priamo. Pouzivatel moze ziskat iba agregacie (pocet, priemer, sucet). Aplikacia ukazuje, ako sa z nich da odvodit plat konkretnej osoby, a ako tomu zabranit.

Pouziva iba standardnu kniznicu Pythonu 3.10+. Nema externe zavislosti a server pocuva len na `127.0.0.1`.

## Subory

| Subor | Obsah |
|---|---|
| `db.py` | SQLite in-memory databaza: tabulka `zamestnanci` (32 zaznamov) a `krokodily` (15 zaznamov) |
| `api.py` | Povolene agregacie, zakaz priameho dotazu na plat, 4 ochrany |
| `attack.py` | Inferencny utok a experiment v 6 konfiguraciach |
| `server.py` | Maly server, vracia data (JSON) |
| `index.html` | Webova stranka: vyhladavanie krokodilov, statistiky, utok |

## Spustenie

```
python attack.py     # utok vo vypise v konzole (ulohy 4, 5, 7)
python server.py     # web: http://127.0.0.1:8000
```

Stranka ma tri casti pod sebou: vyhladavanie krokodilov, formular pre agregacne dotazy (s prepinacom „Bez ochrany / S ochranou“) a tlacidlo, ktore spusti utok vo vsetkych konfiguraciach.

## Co sa simuluje

**Ciel:** Ing. Viliam Gator, oddelenie Vyskum, 63 rokov. Je to najstarsi zamestnanec v databaze. Jeho plat je 4200 €, ale utocnik ho nepozna.

**Utok (differencing):** utocnik pozna oddelenie a vek ciela. Polozi styri povolene dotazy:

1. `SUM(plat)` pre oddelenie Vyskum
2. `SUM(plat)` pre oddelenie Vyskum a vek ≤ 62
3. `COUNT(*)` pre oddelenie Vyskum
4. `COUNT(*)` pre oddelenie Vyskum a vek ≤ 62

Z rozdielu poctov (9 − 8 = 1) vie, ze skupiny sa lisia prave jednou osobou. Rozdiel suctov je potom jej plat: 33 400 − 29 200 = **4 200 €**.

## Ako to skusit rucne na webe

1. V casti Statistiky zamestnancov vyber „Sucet platov“, oddelenie „Vyskum“, rezim „Bez ochrany“ a klikni na „Spytat sa“.
2. Zopakuj dotaz s „vek do“ = 62 a odpocitaj oba vysledky.
3. Vyber „Plat (zakazane)“ a dostanes odmietnutie.
4. Prepni na „S ochranou“ a zopakuj kroky 1 a 2. Druhy dotaz sa zamietne.

Pozn.: rezim „S ochranou“ si pamata historiu dotazov, kym bezi server. Ak chces zacat odznova, restartuj `server.py`.

## Ochranne opatrenia (`api.py`)

| Ochrana | Co robi |
|---|---|
| Minimalna velkost skupiny (k=5) | Zamietne dotaz, ktory by zahrnal menej ako 5 osob. Skupiny s jednou osobou su zakazane vzdy. |
| Obmedzenie podobnych dotazov | Zamietne dotaz, ak sa jeho mnozina riadkov lisi od uz zodpovedaneho dotazu o menej ako 3 osoby. |
| Zaokruhlovanie | Vysledky sa zaokruhlia na nasobok 500 €. |
| Nahodny sum | K suctom a priemerom sa prida nahodny sum. Opakovany identicky dotaz vrati ulozenu odpoved, takze sum sa neda spriemerovat. |

## Vysledky experimentu (uloha 7)

| Konfiguracia | Vysledok utoku | Vysvetlenie |
|---|---|---|
| Bez ochrany | Uspesny, presne 4200 € | Rozdiel dvoch suctov izoluje jednu osobu. |
| Iba min. velkost skupiny | **Stale uspesny** | Obe skupiny maju ≥ 8 clenov, takze prejdu. Lisia sa vsak o jedneho cloveka. Tato ochrana sama nestaci. |
| Obmedzenie podobnych dotazov | Zablokovany | Druhy dotaz sa lisi od prveho o 1 osobu, preto sa zamietne. |
| Zaokruhlovanie na 500 € | Ciastocne uspesny, odhad 4500 € | Utocnik dostane len hruby odhad s chybou radovo stovky eur. |
| Nahodny sum ±1500 € | Neuspesny, odhad nepouzitelny | Sum je vacsi nez plat jednej osoby, takze rozdiel je nespolahlivy. |
| Vsetky ochrany spolu | Zablokovany | Zasiahne najma obmedzenie podobnych dotazov. |

**Funguje utok po zapnuti ochrany?** Zavisi od ochrany. Samotna minimalna velkost skupiny ho nezastavi, lebo sa zameriava na male skupiny, kym utok vyuziva rozdiel dvoch velkych skupin. Obmedzenie podobnych dotazov ho zastavi uplne. Zaokruhlovanie a sum ho neblokuju, ale znehodnotia vysledok. Spolu poskytuju vrstvenu ochranu. Ziadna z nich vsak nie je dokonala. Utocnik moze napriklad skusit rozne kombinacie filtrov, ktore sa od seba lisia o ≥ 3 osoby. Preto sa v praxi pouziva aj limit poctu dotazov alebo diferencialna sukromnost.
