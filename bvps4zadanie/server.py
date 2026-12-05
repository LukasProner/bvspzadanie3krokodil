"""Jednoduchy server. Stranka je v index.html, tu su len data (JSON).

Spustenie:  python server.py   ->   http://127.0.0.1:8000
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from api import AggregateAPI, Ochrana, PLNA_OCHRANA, QueryError
from attack import spusti_experiment
from db import vytvor_db

HOST, PORT = "127.0.0.1", 8000
FOLDER = Path(__file__).parent

conn = vytvor_db()
apis = {
    "bez": AggregateAPI(conn, Ochrana()),
    "plna": AggregateAPI(conn, PLNA_OCHRANA),
}


def krokodily(q):
    hladany = "%" + q.get("q", [""])[0] + "%"
    return conn.execute(
        "SELECT meno, druh, vek, dlzka_m, vaha_kg, vybeh FROM krokodily "
        "WHERE meno LIKE ? OR druh LIKE ? ORDER BY meno",
        (hladany, hladany),
    ).fetchall()


def cislo(text):
    return int(text) if text.isdigit() else None


def statistiky(q):
    api = apis.get(q.get("rezim", ["bez"])[0], apis["bez"])
    try:
        vysledok = api.query(
            q.get("funkcia", [""])[0],
            q.get("oddelenie", [""])[0] or None,
            cislo(q.get("vek_od", [""])[0]),
            cislo(q.get("vek_do", [""])[0]),
        )
        return {"vysledok": vysledok}
    except QueryError as chyba:
        return {"chyba": str(chyba)}


def utok():
    return [
        {
            "nazov": nazov,
            "kroky": [{"popis": p, "odpoved": o, "chyba": c} for p, o, c in v.kroky],
            "odhad": v.odhad,
            "skutocny": v.skutocny,
            "verdikt": v.verdikt,
        }
        for nazov, v in spusti_experiment()
    ]


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlparse(self.path)
        q = parse_qs(url.query)
        if url.path == "/":
            self.posli((FOLDER / "index.html").read_bytes(), "text/html; charset=utf-8")
        elif url.path == "/krokodil.jpg":
            self.posli((FOLDER / "krokodil.jpg").read_bytes(), "image/jpeg")
        elif url.path == "/api/krokodily":
            self.posli_json(krokodily(q))
        elif url.path == "/api/statistiky":
            self.posli_json(statistiky(q))
        elif url.path == "/api/utok":
            self.posli_json(utok())
        else:
            self.posli(b"Nenajdene", "text/plain", 404)

    def posli_json(self, data):
        self.posli(json.dumps(data).encode(), "application/json")

    def posli(self, telo, typ, kod=200):
        self.send_response(kod)
        self.send_header("Content-Type", typ)
        self.send_header("Content-Length", str(len(telo)))
        self.end_headers()
        self.wfile.write(telo)


if __name__ == "__main__":
    print(f"Server bezi na http://{HOST}:{PORT}")
    HTTPServer((HOST, PORT), Handler).serve_forever()
