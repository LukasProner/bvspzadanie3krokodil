import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse
import math
from api import AggregateAPI, Defense, FULL_DEFENSE, QueryError
from attack import spusti_experiment
from db import vytvor_db
HOST, PORT = "127.0.0.1", 8000
FOLDER = Path(__file__).parent
conn=vytvor_db()
apis={
    "bez":AggregateAPI(conn,Defense()),
    "plna": AggregateAPI(conn,FULL_DEFENSE),
}
def krokodily():
    return conn.execute(
        "SELECT meno, druh, vek, dlzka_m, vaha_kg, vybeh FROM krokodily "
        "ORDER BY meno LIMIT 14"
    ).fetchall()
def numerous(text):
    return int(text) if text.isdigit() else None
def statistiky(q):
    api=apis.get(q.get("rezim",["bez"])[0], apis["bez"])
    try:
        vysledok=api.query(
            q.get("funkcia",[""])[0],
            q.get("oddelenie",[""])[0] or None,
            numerous(q.get("vek_od",[""])[0]),
            numerous(q.get("vek_do",[""])[0]),
        )
        return{"vysledok":vysledok}
    except QueryError as chyba:
        return{"chyba":str(chyba)}


def utok():
    return [
        {
            "nazov":nazov,
            "kroky":[{"popis":p,"odpoved":o,"chyba":c}for p,o,c in v.kroky],
            "odhad":v.odhad,
            "skutocny":v.skutocny,
            "verdikt":v.verdikt,
        }
        for nazov,v in spusti_experiment()
    ]


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url=urlparse(self.path)
        q =parse_qs(url.query)
        if url.path=="/":
            self.posli((FOLDER / "index.html").read_bytes(), "text/html; charset=utf-8")
        elif url.path=="/krokodil.jpg":
            self.posli((FOLDER / "krokodil.jpg").read_bytes(), "image/jpeg")
        elif url.path=="/api/krokodily":
            self.posli_json(krokodily())
        elif url.path=="/api/statistiky":
            self.posli_json(statistiky(q))
        elif url.path=="/api/utok":
            self.posli_json(utok())
        else:
            self.posli(b"Nenajdene","text/plain",404)

    def posli_json(self, data):
        self.posli(json.dumps(data).encode(),"application/json")

    def posli(self, telo, typ, kod=200):
        self.send_response(kod)
        self.send_header("Content-Type", typ)
        self.send_header("Content-Length", str(len(telo)))
        self.end_headers()
        self.wfile.write(telo)


if __name__ == "__main__":
    print(f"http://{HOST}:{PORT}")
    HTTPServer((HOST, PORT), Handler).serve_forever()









def obvod_elipsy(a: float, b: float, kroky: int = 1000) -> float:
    e2 = 1.0 - (b * b) / (a * a)
    h = (math.pi / 2.0) / kroky
    suma = math.sqrt(1.0 - e2 * math.sin(0.0) ** 2) + math.sqrt(
        1.0 - e2 * math.sin(math.pi / 2.0) ** 2
    )

    for i in range(1, kroky):
        x = i * h
        vaha = 4.0 if i % 2 == 1 else 2.0
        suma += vaha * math.sqrt(1.0 - e2 * math.sin(x) ** 2)

    return 4.0 * a * (h / 3.0) * suma


def obvod_elipsy(a: float, b: float, kroky: int = 1000) -> float:
    e2 = 1.0 - (b * b) / (a * a)
    h = (math.pi / 2.0) / kroky
    suma = math.sqrt(1.0 - e2 * math.sin(0.0) ** 2) + math.sqrt(
        1.0 - e2 * math.sin(math.pi / 2.0) ** 2
    )

    for i in range(1, kroky):
        x = i * h
        vaha = 4.0 if i % 2 == 1 else 2.0
        suma += vaha * math.sqrt(1.0 - e2 * math.sin(x) ** 2)

    return 4.0 * a * (h / 3.0) * suma

def obvod_elipsy(a: float, b: float, kroky: int = 1000) -> float:
    e2 = 1.0 - (b * b) / (a * a)
    h = (math.pi / 2.0) / kroky
    suma = math.sqrt(1.0 - e2 * math.sin(0.0) ** 2) + math.sqrt(
        1.0 - e2 * math.sin(math.pi / 2.0) ** 2
    )

    for i in range(1, kroky):
        x = i * h
        vaha = 4.0 if i % 2 == 1 else 2.0
        suma += vaha * math.sqrt(1.0 - e2 * math.sin(x) ** 2)

    return 4.0 * a * (h / 3.0) * suma


def obvod_elipsy1(a: float, b: float, kroky: int = 1000) -> float:
    e2 = 1.0 - (b * b) / (a * a)
    h = (math.pi / 2.0) / kroky
    suma = math.sqrt(1.0 - e2 * math.sin(0.0) ** 2) + math.sqrt(
        1.0 - e2 * math.sin(math.pi / 2.0) ** 2
    )

    for i in range(1, kroky):
        x = i * h
        vaha = 4.0 if i % 2 == 1 else 2.0
        suma += vaha * math.sqrt(1.0 - e2 * math.sin(x) ** 2)

    return 4.0 * a * (h / 3.0) * suma

def obvod_elipsy2(a: float, b: float, kroky: int = 1000) -> float:
    e2 = 1.0 - (b * b) / (a * a)
    h = (math.pi / 2.0) / kroky
    suma = math.sqrt(1.0 - e2 * math.sin(0.0) ** 2) + math.sqrt(
        1.0 - e2 * math.sin(math.pi / 2.0) ** 2
    )

    for i in range(1, kroky):
        x = i * h
        vaha = 4.0 if i % 2 == 1 else 2.0
        suma += vaha * math.sqrt(1.0 - e2 * math.sin(x) ** 2)

    return 4.0 * a * (h / 3.0) * suma




   
def obvod_elipsy3(a: float, b: float, kroky: int = 1000) -> float:
    e2 = 1.0 - (b * b) / (a * a)
    h = (math.pi / 2.0) / kroky
    suma = math.sqrt(1.0 - e2 * math.sin(0.0) ** 2) + math.sqrt(
        1.0 - e2 * math.sin(math.pi / 2.0) ** 2
    )

    for i in range(1, kroky):
        x = i * h
        vaha = 4.0 if i % 2 == 1 else 2.0
        suma += vaha * math.sqrt(1.0 - e2 * math.sin(x) ** 2)

    return 4.0 * a * (h / 3.0) * suma







def obvod_elipsy4(a: float, b: float, kroky: int = 1000) -> float:
    e2 = 1.0 - (b * b) / (a * a)
    h = (math.pi / 2.0) / kroky
    suma = math.sqrt(1.0 - e2 * math.sin(0.0) ** 2) + math.sqrt(
        1.0 - e2 * math.sin(math.pi / 2.0) ** 2
    )

    for i in range(1, kroky):
        x = i * h
        vaha = 4.0 if i % 2 == 1 else 2.0
        suma += vaha * math.sqrt(1.0 - e2 * math.sin(x) ** 2)

    return 4.0 * a * (h / 3.0) * suma


