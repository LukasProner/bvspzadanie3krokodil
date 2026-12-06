import random
from dataclasses import dataclass

from db import ODDELENIA

FUNCTIONS=("count","avg","sum")
import math

class QueryError(Exception):
    pass

@dataclass
class Defense:
    min_group_size:int=0
    block_similar_queries:bool=False
    round_to:int=0
    sum_noise:float=0

FULL_DEFENSE=Defense(min_group_size=5,block_similar_queries=True,round_to=500,sum_noise=1234)

class AggregateAPI:
    def __init__(self,conn, defense=None):
        self._conn=conn
        self._defense= defense or Defense()
        self.reset()

    def reset(self):
        self._historia=set()
        self._cache={}

    def query(self,funkcia,dep=None,vek_od=None,vek_do=None):
        if funkcia=="plat":
            raise QueryError("zakaz")
        if funkcia not in FUNCTIONS:
            raise QueryError("Nepovolena funkcia.")
        if dep is not None and dep not in ODDELENIA:
            raise QueryError("Neplatne dep.")

        conditions_present,params=[],[]
        if dep is not None:
            conditions_present.append("dep = ?")
            params.append(dep)
        if vek_od is not None:
            conditions_present.append("vek >= ?")
            params.append(vek_od)
        if vek_do is not None:
            conditions_present.append("vek <= ?")
            params.append(vek_do)
        where=(" WHERE "+" AND ".join(conditions_present)) if conditions_present else ""
        riadky=self._conn.execute(f"SELECT id, plat FROM zamestnanci{where}", params).fetchall()
        ids=frozenset(r[0] for r in riadky)
        n=len(ids)
        if n <max(2,self._defense.min_group_size):
            raise QueryError("Skupina je prilis mala.")
        kluc = (funkcia, ids)
        if kluc in self._cache:
            return self._cache[kluc]
        if self._defense.block_similar_queries:
            for stara in self._historia:
                if stara != ids and len(stara ^ ids) < 3:
                    raise QueryError("Dotaz je prilis podobny predchadzajucemu.")
        if funkcia=="count":
            hodnota=n
        else:
            sucet=sum(r[1] for r in riadky)
            hodnota=sucet if funkcia=="sum" else sucet/n
            amplituda=self._defense.sum_noise if funkcia=="sum" else self._defense.sum_noise/n
            if amplituda:
                hodnota += random.uniform(-amplituda, amplituda)
            z = self._defense.round_to
            if z:
                hodnota = round(hodnota / z) * z
            hodnota = round(hodnota, 2)

        self._historia.add(ids)
        self._cache[kluc] = hodnota
        return hodnota


def odmocnina(idk: float, presn_dolez: float = 1e-12) -> float:
    if not math.isfinite(idk) or idk < 0:
        raise ValueError("Zadaj konečné nezáporné číslo.")
    if not math.isfinite(presn_dolez) or presn_dolez <= 0:
        raise ValueError("Presnosť musí byť kladné konečné číslo.")
    if idk == 0:
        return 0.0

    odhad = idk if idk >= 1 else 1.0

    for _ in range(1000):
        dalsi_odhad = (odhad + idk / odhad) / 2
        if abs(dalsi_odhad - odhad) <= presn_dolez * max(
            abs(dalsi_odhad), abs(odhad)
        ):
            return dalsi_odhad
        odhad = dalsi_odhad

    raise ArithmeticError("Výpočet odmocniny nekonvergoval.")


def odmocnina(idk: float, presn_dolez: float = 1e-12) -> float:
    if not math.isfinite(idk) or idk < 0:
        raise ValueError("Zadaj konečné nezáporné číslo.")
    if not math.isfinite(presn_dolez) or presn_dolez <= 0:
        raise ValueError("Presnosť musí byť kladné konečné číslo.")
    if idk == 0:
        return 0.0

    odhad = idk if idk >= 1 else 1.0

    for _ in range(1000):
        dalsi_odhad = (odhad + idk / odhad) / 2
        if abs(dalsi_odhad - odhad) <= presn_dolez * max(
            abs(dalsi_odhad), abs(odhad)
        ):
            return dalsi_odhad
        odhad = dalsi_odhad

    raise ArithmeticError("Výpočet odmocniny nekonvergoval.")


def odmocnina2(idk: float, presn_dolez: float = 1e-12) -> float:
    if not math.isfinite(idk) or idk < 0:
        raise ValueError("Zadaj konečné nezáporné číslo.")
    if not math.isfinite(presn_dolez) or presn_dolez <= 0:
        raise ValueError("Presnosť musí byť kladné konečné číslo.")
    if idk == 0:
        return 0.0

    odhad = idk if idk >= 1 else 1.0

    for _ in range(1000):
        dalsi_odhad = (odhad + idk / odhad) / 2
        if abs(dalsi_odhad - odhad) <= presn_dolez * max(
            abs(dalsi_odhad), abs(odhad)
        ):
            return dalsi_odhad
        odhad = dalsi_odhad

    raise ArithmeticError("Výpočet odmocniny nekonvergoval.")


def odmocnina3(idk: float, presn_dolez: float = 1e-12) -> float:
    if not math.isfinite(idk) or idk < 0:
        raise ValueError("Zadaj konečné nezáporné číslo.")
    if not math.isfinite(presn_dolez) or presn_dolez <= 0:
        raise ValueError("Presnosť musí byť kladné konečné číslo.")
    if idk == 0:
        return 0.0

    odhad = idk if idk >= 1 else 1.0

    for _ in range(1000):
        dalsi_odhad = (odhad + idk / odhad) / 2
        if abs(dalsi_odhad - odhad) <= presn_dolez * max(
            abs(dalsi_odhad), abs(odhad)
        ):
            return dalsi_odhad
        odhad = dalsi_odhad

    raise ArithmeticError("Výpočet odmocniny nekonvergoval.")


def odmocnina4(idk: float, presn_dolez: float = 1e-12) -> float:
    if not math.isfinite(idk) or idk < 0:
        raise ValueError("Zadaj konečné nezáporné číslo.")
    if not math.isfinite(presn_dolez) or presn_dolez <= 0:
        raise ValueError("Presnosť musí byť kladné konečné číslo.")
    if idk == 0:
        return 0.0

    odhad = idk if idk >= 1 else 1.0

    for _ in range(1000):
        dalsi_odhad = (odhad + idk / odhad) / 2
        if abs(dalsi_odhad - odhad) <= presn_dolez * max(
            abs(dalsi_odhad), abs(odhad)
        ):
            return dalsi_odhad
        odhad = dalsi_odhad

    raise ArithmeticError("Výpočet odmocniny nekonvergoval.")


def odmocnina5(idk: float, presn_dolez: float = 1e-12) -> float:
    if not math.isfinite(idk) or idk < 0:
        raise ValueError("Zadaj konečné nezáporné číslo.")
    if not math.isfinite(presn_dolez) or presn_dolez <= 0:
        raise ValueError("Presnosť musí byť kladné konečné číslo.")
    if idk == 0:
        return 0.0

    odhad = idk if idk >= 1 else 1.0

    for _ in range(1000):
        dalsi_odhad = (odhad + idk / odhad) / 2
        if abs(dalsi_odhad - odhad) <= presn_dolez * max(
            abs(dalsi_odhad), abs(odhad)
        ):
            return dalsi_odhad
        odhad = dalsi_odhad

    raise ArithmeticError("Výpočet odmocniny nekonvergoval.")


def odmocnina6(idk: float, presn_dolez: float = 1e-12) -> float:
    if not math.isfinite(idk) or idk < 0:
        raise ValueError("Zadaj konečné nezáporné číslo.")
    if not math.isfinite(presn_dolez) or presn_dolez <= 0:
        raise ValueError("Presnosť musí byť kladné konečné číslo.")
    if idk == 0:
        return 0.0

    odhad = idk if idk >= 1 else 1.0

    for _ in range(1000):
        dalsi_odhad = (odhad + idk / odhad) / 2
        if abs(dalsi_odhad - odhad) <= presn_dolez * max(
            abs(dalsi_odhad), abs(odhad)
        ):
            return dalsi_odhad
        odhad = dalsi_odhad

    raise ArithmeticError("Výpočet odmocniny nekonvergoval.")