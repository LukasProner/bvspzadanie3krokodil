"""Inferencny utok (differencing attack) a experiment s roznymi ochranami."""
import sys
from dataclasses import dataclass, field

from api import AggregateAPI, Ochrana, PLNA_OCHRANA, QueryError
from db import CIEL, skutocny_plat_ciela, vytvor_db

KONFIGURACIE = (
    ("Bez ochrany", Ochrana()),
    ("Min. velkost skupiny (k=5)", Ochrana(min_skupina=5)),
    ("Obmedzenie podobnych dotazov", Ochrana(obmedzenie_podobnych=True)),
    ("Zaokruhlovanie na 500 €", Ochrana(zaokruhlenie=500)),
    ("Nahodny sum ±1500 €", Ochrana(sum_noise=1500)),
    ("Vsetky ochrany spolu", PLNA_OCHRANA),
)


@dataclass
class Vysledok:
    kroky: list = field(default_factory=list)   # (popis, odpoved alebo None, chyba alebo None)
    odhad: float | None = None
    skutocny: int = 0
    verdikt: str = ""


def spusti_utok(api, skutocny_plat):
    """Utocnik pozna oddelenie a vek ciela (je najstarsi vo Vyskume).

    SUM(oddelenie) - SUM(oddelenie, vek <= vek_ciela-1) = plat ciela,
    COUNT-y overia, ze rozdiel mnozin je prave 1 osoba.
    """
    odd, vek = CIEL["oddelenie"], CIEL["vek"]
    v = Vysledok(skutocny=skutocny_plat)

    def pytaj(popis, funkcia, **filtre):
        try:
            hodnota = api.query(funkcia, oddelenie=odd, **filtre)
            v.kroky.append((popis, hodnota, None))
            return hodnota
        except QueryError as e:
            v.kroky.append((popis, None, str(e)))
            return None

    sum_a = pytaj(f"SUM(plat) WHERE oddelenie='{odd}'", "sum")
    sum_b = pytaj(f"SUM(plat) WHERE oddelenie='{odd}' AND vek <= {vek - 1}", "sum", vek_do=vek - 1)
    cnt_a = pytaj(f"COUNT(*) WHERE oddelenie='{odd}'", "count")
    cnt_b = pytaj(f"COUNT(*) WHERE oddelenie='{odd}' AND vek <= {vek - 1}", "count", vek_do=vek - 1)

    if None in (sum_a, sum_b, cnt_a, cnt_b):
        v.verdikt = "UTOK ZABLOKOVANY - aspon jeden dotaz bol zamietnuty."
        return v
    if cnt_a - cnt_b != 1:
        v.verdikt = "UTOK NEUSPESNY - rozdiel skupin nie je jedna osoba."
        return v

    v.odhad = sum_a - sum_b
    chyba = abs(v.odhad - skutocny_plat)
    if chyba == 0:
        v.verdikt = "UTOK USPESNY - presny plat prezradeny."
    elif chyba <= 0.15 * skutocny_plat:
        v.verdikt = f"UTOK CIASTOCNE USPESNY - odhad s chybou {chyba:.0f} €."
    else:
        v.verdikt = f"UTOK NEUSPESNY - odhad je nepouzitelny (chyba {chyba:.0f} €)."
    return v


def spusti_experiment(konfiguracie=KONFIGURACIE):
    conn = vytvor_db()
    plat = skutocny_plat_ciela(conn)
    return [(nazov, spusti_utok(AggregateAPI(conn, o), plat)) for nazov, o in konfiguracie]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"Ciel: {CIEL['meno']} ({CIEL['oddelenie']}, {CIEL['vek']} rokov)\n")
    for nazov, vys in spusti_experiment():
        print(f"=== {nazov} ===")
        for popis, odpoved, chyba in vys.kroky:
            print(f"  {popis}\n      -> {odpoved if chyba is None else 'ZAMIETNUTE: ' + chyba}")
        if vys.odhad is not None:
            print(f"  Vypocitany plat: {vys.odhad:.0f} €  (skutocny: {vys.skutocny} €)")
        print(f"  {vys.verdikt}\n")
