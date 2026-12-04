"""Povolené agregačné dotazy nad tabuľkou zamestnanci + ochranné opatrenia.

Stĺpec `plat` sa nikdy nevracia priamo. Povolené sú iba count / avg / sum
s filtrami oddelenie, vek_od, vek_do (allowlist, žiadne surové SQL od používateľa).
"""
import random
from dataclasses import dataclass

from db import ODDELENIA

FUNKCIE = ("count", "avg", "sum")
ZAKLADNA_MIN_SKUPINA = 2   # skupina s 1 osobou = priamy únik platu, zakázané vždy
MIN_ROZDIEL_DOTAZOV = 3    # ochrana "obmedzenie podobných dotazov"

_rng = random.SystemRandom()


class QueryError(Exception):
    """Dotaz bol zamietnutý (správa je bezpečná na zobrazenie používateľovi)."""


@dataclass(frozen=True)
class Ochrana:
    min_skupina: int = 0                  # 0 = vypnuté; inak minimálna veľkosť skupiny k
    obmedzenie_podobnych: bool = False    # zamietne dotazy takmer zhodné s predchádzajúcimi
    zaokruhlenie: int = 0                 # 0 = vypnuté; zaokrúhli na násobok (napr. 500)
    sum_noise: float = 0                  # 0 = vypnuté; amplitúda náhodného šumu v € pre súčet


PLNA_OCHRANA = Ochrana(min_skupina=5, obmedzenie_podobnych=True, zaokruhlenie=500, sum_noise=1500)


def _vek(hodnota):
    if hodnota is None:
        return None
    if isinstance(hodnota, bool) or not isinstance(hodnota, int) or not 0 <= hodnota <= 150:
        raise QueryError("Neplatný vek.")
    return hodnota


class AggregateAPI:
    def __init__(self, conn, ochrana=Ochrana()):
        self._conn = conn
        self._ochrana = ochrana
        self.reset()

    def reset(self):
        self._historia = set()   # množiny id, na ktoré sme už odpovedali
        self._cache = {}         # (funkcia, množina id) -> odpoveď (bráni spriemerovaniu šumu)

    def query(self, funkcia, oddelenie=None, vek_od=None, vek_do=None):
        if funkcia == "plat":
            raise QueryError("Priamy dotaz na plat je zakázaný.")
        if funkcia not in FUNKCIE:
            raise QueryError("Nepovolená funkcia.")
        if oddelenie is not None and oddelenie not in ODDELENIA:
            raise QueryError("Neplatné oddelenie.")
        vek_od, vek_do = _vek(vek_od), _vek(vek_do)

        podmienky, parametre = [], []
        if oddelenie is not None:
            podmienky.append("oddelenie = ?")
            parametre.append(oddelenie)
        if vek_od is not None:
            podmienky.append("vek >= ?")
            parametre.append(vek_od)
        if vek_do is not None:
            podmienky.append("vek <= ?")
            parametre.append(vek_do)
        where = (" WHERE " + " AND ".join(podmienky)) if podmienky else ""
        riadky = self._conn.execute(f"SELECT id, plat FROM zamestnanci{where}", parametre).fetchall()

        ids = frozenset(r[0] for r in riadky)
        n = len(ids)
        if n < max(ZAKLADNA_MIN_SKUPINA, self._ochrana.min_skupina):
            raise QueryError("Skupina je príliš malá.")

        kluc = (funkcia, ids)
        if kluc in self._cache:
            return self._cache[kluc]
        if self._ochrana.obmedzenie_podobnych:
            for predchadzajuca in self._historia:
                if predchadzajuca != ids and len(predchadzajuca ^ ids) < MIN_ROZDIEL_DOTAZOV:
                    raise QueryError("Dotaz je príliš podobný predchádzajúcemu.")

        if funkcia == "count":
            hodnota = n
        else:
            sucet = sum(r[1] for r in riadky)
            hodnota = sucet if funkcia == "sum" else sucet / n
            amplituda = self._ochrana.sum_noise if funkcia == "sum" else self._ochrana.sum_noise / n
            if amplituda:
                hodnota += _rng.uniform(-amplituda, amplituda)
            z = self._ochrana.zaokruhlenie
            if z:
                hodnota = round(hodnota / z) * z
            hodnota = round(hodnota, 2)

        self._historia.add(ids)
        self._cache[kluc] = hodnota
        return hodnota
