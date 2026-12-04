"""Syntetická databáza krokodílieho ústavu (SQLite in-memory, reprodukovateľný seed)."""
import random
import sqlite3

ODDELENIA = ("Veterina", "Ošetrovatelia", "Výskum", "Administratíva")

# Cieľ inferenčného útoku: najstarší zamestnanec oddelenia Výskum (ostatní majú <= 58 rokov).
CIEL = {"meno": "Ing. Viliam Gator", "oddelenie": "Výskum", "vek": 63, "plat": 4200}

_MENA = ("Peter", "Jana", "Martin", "Eva", "Tomáš", "Lucia", "Michal", "Zuzana", "Juraj", "Katarína")
_PRIEZVISKA = ("Novák", "Kováč", "Horváth", "Varga", "Tóth", "Baláž", "Kollár", "Szabó", "Polák", "Marek")
_ZAKLADNY_PLAT = {"Veterina": 3800, "Ošetrovatelia": 2200, "Výskum": 3500, "Administratíva": 2000}

_KROKODILY = (
    ("Gustav", "Krokodíl nílsky", 55, 5.2, 750, "Nílsky breh"),
    ("Sobek", "Krokodíl nílsky", 32, 4.1, 420, "Nílsky breh"),
    ("Kleopatra", "Krokodíl nílsky", 27, 3.4, 260, "Nílsky breh"),
    ("Lolong", "Krokodíl morský", 60, 5.8, 900, "Lagúna"),
    ("Brutus", "Krokodíl morský", 41, 4.9, 610, "Lagúna"),
    ("Cassius", "Krokodíl morský", 18, 3.0, 190, "Lagúna"),
    ("Mississippi Joe", "Aligátor mississippský", 35, 3.6, 280, "Močiar"),
    ("Bayou", "Aligátor mississippský", 22, 2.9, 150, "Močiar"),
    ("Lady Snap", "Aligátor mississippský", 14, 2.4, 95, "Močiar"),
    ("Černý Peter", "Kajman čierny", 29, 3.7, 300, "Amazonka"),
    ("Pirana", "Kajman čierny", 12, 2.3, 85, "Amazonka"),
    ("Ganga", "Gaviál indický", 24, 4.3, 190, "Riečny tok"),
    ("Yamuna", "Gaviál indický", 19, 3.8, 150, "Riečny tok"),
    ("Mokrý Milo", "Krokodíl sladkovodný", 16, 2.1, 60, "Jaskyňa"),
    ("Drobček", "Krokodíl krátkohlavý", 9, 1.2, 25, "Terárium"),
)


def vytvor_db():
    """Vytvorí in-memory databázu so 41 zamestnancami a 15 krokodílmi."""
    rnd = random.Random(42)
    conn = sqlite3.connect(":memory:")
    conn.execute(
        "CREATE TABLE zamestnanci (id INTEGER PRIMARY KEY, meno TEXT NOT NULL, "
        "oddelenie TEXT NOT NULL, vek INTEGER NOT NULL, plat INTEGER NOT NULL)"
    )
    conn.execute(
        "CREATE TABLE krokodily (id INTEGER PRIMARY KEY, meno TEXT NOT NULL, druh TEXT NOT NULL, "
        "vek INTEGER NOT NULL, dlzka_m REAL NOT NULL, vaha_kg INTEGER NOT NULL, vybeh TEXT NOT NULL)"
    )

    zamestnanci = []
    for i in range(40):
        oddelenie = ODDELENIA[i % len(ODDELENIA)]
        vek = rnd.randint(24, 58)
        plat = _ZAKLADNY_PLAT[oddelenie] + rnd.randint(-300, 600) + (vek - 24) * 10
        meno = f"{rnd.choice(_MENA)} {rnd.choice(_PRIEZVISKA)}"
        zamestnanci.append((meno, oddelenie, vek, round(plat, -1)))
    zamestnanci.append((CIEL["meno"], CIEL["oddelenie"], CIEL["vek"], CIEL["plat"]))

    conn.executemany(
        "INSERT INTO zamestnanci (meno, oddelenie, vek, plat) VALUES (?, ?, ?, ?)", zamestnanci
    )
    conn.executemany(
        "INSERT INTO krokodily (meno, druh, vek, dlzka_m, vaha_kg, vybeh) VALUES (?, ?, ?, ?, ?, ?)",
        _KROKODILY,
    )
    conn.commit()
    return conn


def skutocny_plat_ciela(conn):
    """Iba pre vyhodnotenie simulácie (porovnanie s odhadom útočníka)."""
    return conn.execute("SELECT plat FROM zamestnanci WHERE meno = ?", (CIEL["meno"],)).fetchone()[0]
