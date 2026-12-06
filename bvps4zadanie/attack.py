import sys
from dataclasses import dataclass, field

from api import AggregateAPI, Defense, FULL_DEFENSE, QueryError
from db import skutocny_plat_zamestnanca, vytvor_db

KONFIGURACIE = (
    ("bez ochrany", Defense()),
    ("min. velkost skupiny 5", Defense(min_group_size=5)),
    ("obmedzenie podobnych dotazov", Defense(block_similar_queries=True)),
    ("zaokruhlovanie na 500", Defense(round_to=500)),
    ("nahodny sum 1500", Defense(sum_noise=1500)),
    ("vsetky ochrany spolu", FULL_DEFENSE),
)


@dataclass
class Vysledok:
    kroky: list = field(default_factory=list)
    odhad: float | None = None
    skutocny: int = 0
    verdikt: str = ""


def try_to_attack(api, salary_of_man):
    v = Vysledok(skutocny=salary_of_man)

    def tryToAsk(popis, funkcia, **filtre):
        try:
            hodnota = api.query(funkcia, oddelenie="Vyskum", **filtre)
            v.kroky.append((popis, hodnota, None))
            return hodnota
        except QueryError as e:
            v.kroky.append((popis, None, str(e)))
            return None

    cnt_a = tryToAsk("COUNT(*) WHERE oddelenie='Vyskum'", "count")
    cnt_b = tryToAsk(
        "COUNT(*) WHERE oddelenie='Vyskum' AND vek <= 99",
        "count",
        vek_do=99,
    )

    if None in (cnt_a, cnt_b):
        v.verdikt = "UTOK ZABLOKOVANY - aspon jeden dotaz bol zamietnuty."
        return v
    if cnt_a - cnt_b != 1:
        v.verdikt = "UTOK NEUSPESNY - rozdiel skupin nie je jedna osoba."
        return v

    sum_a = tryToAsk("SUM(plat) WHERE oddelenie='Vyskum'", "sum")
    sum_b = tryToAsk(
        "SUM(plat) WHERE oddelenie='Vyskum' AND vek <= 99",
        "sum",
        vek_do=99,
    )

    if None in (sum_a, sum_b):
        v.verdikt = "UTOK ZABLOKOVANY - aspon jeden dotaz bol zamietnuty."
        return v

    v.odhad = sum_a - sum_b
    chyba = abs(v.odhad - salary_of_man)
    if chyba == 0:
        v.verdikt = "UTOK USPESNY - presny plat prezradeny."
    elif chyba <= 0.15 * salary_of_man:
        v.verdikt = f"UTOK CIASTOCNE USPESNY - odhad s chybou {chyba:.0f} €."
    else:
        v.verdikt = f"UTOK NEUSPESNY - odhad je nepouzitelny (chyba {chyba:.0f} €)."
    return v


def spusti_experiment(konfiguracie=KONFIGURACIE):
    conn = vytvor_db()
    plat = skutocny_plat_zamestnanca(conn, "Marek")
    return [(nazov, try_to_attack(AggregateAPI(conn, o), plat)) for nazov, o in konfiguracie]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print("Zamestnanec: Marek (Vyskum, 100 rokov)\n")
    for nazov, vys in spusti_experiment():
        print(f"=== {nazov} ===")
        for popis, odpoved, chyba in vys.kroky:
            print(f"  {popis}\n      -> {odpoved if chyba is None else 'ZAMIETNUTE: ' + chyba}")
        if vys.odhad is not None:
            print(f"  Vypocitany plat: {vys.odhad:.0f} €  (skutocny: {vys.skutocny} €)")
        print(f"  {vys.verdikt}\n")
