"""Databaza krokodilieho ustavu. Data su zapisane pevne nizsie, nic sa negeneruje."""
import sqlite3

ODDELENIA = ("Veterina", "Osetrovatelia", "Vyskum", "Administrativa")

# Ciel utoku: najstarsi zamestnanec oddelenia Vyskum (ostatni maju najviac 56 rokov).
CIEL = {"meno": "Ing. Viliam Gator", "oddelenie": "Vyskum", "vek": 63, "plat": 4200}

# (id, meno, oddelenie, vek, plat)
ZAMESTNANCI = [
    (1, "Peter Novak", "Veterina", 45, 4100),
    (2, "Jana Kovacova", "Veterina", 38, 3900),
    (3, "Martin Horvath", "Veterina", 52, 4400),
    (4, "Eva Vargova", "Veterina", 29, 3600),
    (5, "Tomas Toth", "Veterina", 41, 4000),
    (6, "Lucia Balazova", "Veterina", 34, 3800),
    (7, "Michal Kollar", "Veterina", 47, 4200),
    (8, "Zuzana Polakova", "Veterina", 31, 3700),
    (9, "Juraj Marek", "Osetrovatelia", 36, 2300),
    (10, "Katarina Szaboova", "Osetrovatelia", 27, 2100),
    (11, "Pavol Kral", "Osetrovatelia", 49, 2600),
    (12, "Anna Mala", "Osetrovatelia", 23, 2000),
    (13, "Robert Hudak", "Osetrovatelia", 42, 2400),
    (14, "Maria Dudova", "Osetrovatelia", 55, 2700),
    (15, "Dusan Urban", "Osetrovatelia", 31, 2200),
    (16, "Silvia Benkova", "Osetrovatelia", 38, 2350),
    (17, "Ondrej Sedlak", "Vyskum", 44, 3700),
    (18, "Veronika Mikova", "Vyskum", 33, 3400),
    (19, "Stefan Pavlik", "Vyskum", 51, 3900),
    (20, "Natalia Hruba", "Vyskum", 29, 3300),
    (21, "Adam Zeman", "Vyskum", 38, 3600),
    (22, "Monika Lukacova", "Vyskum", 47, 3800),
    (23, "Filip Danko", "Vyskum", 35, 3500),
    (24, "Alena Cernakova", "Vyskum", 56, 4000),
    (25, CIEL["meno"], CIEL["oddelenie"], CIEL["vek"], CIEL["plat"]),
    (26, "Beata Sykorova", "Administrativa", 40, 2300),
    (27, "Marek Jurik", "Administrativa", 28, 2000),
    (28, "Helena Fialova", "Administrativa", 53, 2600),
    (29, "Igor Bartos", "Administrativa", 45, 2400),
    (30, "Daniela Sebova", "Administrativa", 33, 2100),
    (31, "Roman Gazdik", "Administrativa", 37, 2200),
    (32, "Ivana Molnarova", "Administrativa", 58, 2700),
]

# (id, meno, druh, vek, dlzka_m, vaha_kg, vybeh)
KROKODILY = [
    (1, "Gustav", "Krokodil nilsky", 55, 5.2, 750, "Nilsky breh"),
    (2, "Sobek", "Krokodil nilsky", 32, 4.1, 420, "Nilsky breh"),
    (3, "Kleopatra", "Krokodil nilsky", 27, 3.4, 260, "Nilsky breh"),
    (4, "Lolong", "Krokodil morsky", 60, 5.8, 900, "Laguna"),
    (5, "Brutus", "Krokodil morsky", 41, 4.9, 610, "Laguna"),
    (6, "Cassius", "Krokodil morsky", 18, 3.0, 190, "Laguna"),
    (7, "Mississippi Joe", "Aligator mississippsky", 35, 3.6, 280, "Mociar"),
    (8, "Bayou", "Aligator mississippsky", 22, 2.9, 150, "Mociar"),
    (9, "Lady Snap", "Aligator mississippsky", 14, 2.4, 95, "Mociar"),
    (10, "Cerny Peter", "Kajman cierny", 29, 3.7, 300, "Amazonka"),
    (11, "Pirana", "Kajman cierny", 12, 2.3, 85, "Amazonka"),
    (12, "Ganga", "Gavial indicky", 24, 4.3, 190, "Riecny tok"),
    (13, "Yamuna", "Gavial indicky", 19, 3.8, 150, "Riecny tok"),
    (14, "Mokry Milo", "Krokodil sladkovodny", 16, 2.1, 60, "Jaskyna"),
    (15, "Drobcek", "Krokodil kratkohlavy", 9, 1.2, 25, "Terarium"),
]


def vytvor_db():
    conn = sqlite3.connect(":memory:")
    conn.execute(
        "CREATE TABLE zamestnanci (id INTEGER PRIMARY KEY, meno TEXT, "
        "oddelenie TEXT, vek INTEGER, plat INTEGER)"
    )
    conn.execute(
        "CREATE TABLE krokodily (id INTEGER PRIMARY KEY, meno TEXT, druh TEXT, "
        "vek INTEGER, dlzka_m REAL, vaha_kg INTEGER, vybeh TEXT)"
    )
    conn.executemany("INSERT INTO zamestnanci VALUES (?, ?, ?, ?, ?)", ZAMESTNANCI)
    conn.executemany("INSERT INTO krokodily VALUES (?, ?, ?, ?, ?, ?, ?)", KROKODILY)
    conn.commit()
    return conn


def skutocny_plat_ciela(conn):
    """Iba na porovnanie s odhadom utocnika."""
    return conn.execute("SELECT plat FROM zamestnanci WHERE meno = ?", (CIEL["meno"],)).fetchone()[0]
