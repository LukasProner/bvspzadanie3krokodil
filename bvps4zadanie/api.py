"""Povolene agregacne dotazy nad tabulkou zamestnanci a ochranne opatrenia.

Plat sa nikdy nevracia priamo, len count / avg / sum s filtrami
oddelenie, vek_od a vek_do.
"""
import random
from dataclasses import dataclass

from db import ODDELENIA

FUNKCIE = ("count", "avg", "sum")
ZAKLADNA_MIN_SKUPINA = 2   # skupina s jednou osobou by prezradila jej plat, takze vzdy zakazana
MIN_ROZDIEL_DOTAZOV = 3    # o kolko ludi sa musi novy dotaz lisit od starsich


class QueryError(Exception):
    pass


@dataclass
class Ochrana:
    min_skupina: int = 0                  # 0 = vypnute
    obmedzenie_podobnych: bool = False
    zaokruhlenie: int = 0                 # 0 = vypnute, inak zaokruhli na nasobok (napr. 500)
    sum_noise: float = 0                  # 0 = vypnute, inak amplituda sumu v €


PLNA_OCHRANA = Ochrana(min_skupina=5, obmedzenie_podobnych=True, zaokruhlenie=500, sum_noise=1500)


def _vek(hodnota):
    if hodnota is not None and not 0 <= hodnota <= 150:
        raise QueryError("Neplatny vek.")
    return hodnota


class AggregateAPI:
    def __init__(self, conn, ochrana=None):
        self._conn = conn
        self._ochrana = ochrana or Ochrana()
        self.reset()

    def reset(self):
        self._historia = set()   # mnoziny id, na ktore sme uz odpovedali
        self._cache = {}         # rovnaky dotaz dostane rovnaku odpoved, inak by sa sum dal spriemerovat

    def query(self, funkcia, oddelenie=None, vek_od=None, vek_do=None):
        if funkcia == "plat":
            raise QueryError("Priamy dotaz na plat je zakazany.")
        if funkcia not in FUNKCIE:
            raise QueryError("Nepovolena funkcia.")
        if oddelenie is not None and oddelenie not in ODDELENIA:
            raise QueryError("Neplatne oddelenie.")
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
            raise QueryError("Skupina je prilis mala.")

        kluc = (funkcia, ids)
        if kluc in self._cache:
            return self._cache[kluc]
        if self._ochrana.obmedzenie_podobnych:
            for stara in self._historia:
                if stara != ids and len(stara ^ ids) < MIN_ROZDIEL_DOTAZOV:
                    raise QueryError("Dotaz je prilis podobny predchadzajucemu.")

        if funkcia == "count":
            hodnota = n
        else:
            sucet = sum(r[1] for r in riadky)
            hodnota = sucet if funkcia == "sum" else sucet / n
            amplituda = self._ochrana.sum_noise if funkcia == "sum" else self._ochrana.sum_noise / n
            if amplituda:
                hodnota += random.uniform(-amplituda, amplituda)
            z = self._ochrana.zaokruhlenie
            if z:
                hodnota = round(hodnota / z) * z
            hodnota = round(hodnota, 2)

        self._historia.add(ids)
        self._cache[kluc] = hodnota
        return hodnota
