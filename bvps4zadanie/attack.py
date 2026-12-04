"""Inferenčný útok (differencing attack) a experiment s rôznymi ochranami."""
import sys
from dataclasses import dataclass, field

from api import AggregateAPI, Ochrana, PLNA_OCHRANA, QueryError
from db import CIEL, skutocny_plat_ciela, vytvor_db

KONFIGURACIE = (
    ("Bez ochrany", Ochrana()),
    ("Min. veľkosť skupiny (k=5)", Ochrana(min_skupina=5)),
    ("Obmedzenie podobných dotazov", Ochrana(obmedzenie_podobnych=True)),
    ("Zaokrúhľovanie na 500 €", Ochrana(zaokruhlenie=500)),
    ("Náhodný šum ±1500 €", Ochrana(sum_noise=1500)),
    ("Všetky ochrany spolu", PLNA_OCHRANA),
)


@dataclass
class Vysledok:
    kroky: list = field(default_factory=list)   # (popis, odpoveď alebo None, chyba alebo None)
    odhad: float | None = None
    skutocny: int = 0
    verdikt: str = ""


def spusti_utok(api, skutocny_plat):
    """Útočník pozná oddelenie a vek cieľa (je najstarší vo Výskume).

    SUM(oddelenie) - SUM(oddelenie, vek <= vek_ciela-1) = plat cieľa,
    COUNT-y overia, že rozdiel množín je práve 1 osoba.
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
        v.verdikt = "ÚTOK ZABLOKOVANÝ - aspoň jeden dotaz bol zamietnutý."
        return v
    if cnt_a - cnt_b != 1:
        v.verdikt = "ÚTOK NEÚSPEŠNÝ - rozdiel skupín nie je jedna osoba."
        return v

    v.odhad = sum_a - sum_b
    chyba = abs(v.odhad - skutocny_plat)
    if chyba == 0:
        v.verdikt = "ÚTOK ÚSPEŠNÝ - presný plat prezradený."
    elif chyba <= 0.15 * skutocny_plat:
        v.verdikt = f"ÚTOK ČIASTOČNE ÚSPEŠNÝ - odhad s chybou {chyba:.0f} €."
    else:
        v.verdikt = f"ÚTOK NEÚSPEŠNÝ - odhad je nepoužiteľný (chyba {chyba:.0f} €)."
    return v


def spusti_experiment(konfiguracie=KONFIGURACIE):
    conn = vytvor_db()
    plat = skutocny_plat_ciela(conn)
    return [(nazov, spusti_utok(AggregateAPI(conn, o), plat)) for nazov, o in konfiguracie]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"Cieľ: {CIEL['meno']} ({CIEL['oddelenie']}, {CIEL['vek']} rokov)\n")
    for nazov, vys in spusti_experiment():
        print(f"=== {nazov} ===")
        for popis, odpoved, chyba in vys.kroky:
            print(f"  {popis}\n      -> {odpoved if chyba is None else 'ZAMIETNUTÉ: ' + chyba}")
        if vys.odhad is not None:
            print(f"  Vypočítaný plat: {vys.odhad:.0f} €  (skutočný: {vys.skutocny} €)")
        print(f"  {vys.verdikt}\n")
