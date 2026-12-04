"""Jednoduchá webová aplikácia krokodílieho ústavu (iba stdlib, počúva len na 127.0.0.1).

Spustenie:  python server.py   ->   http://127.0.0.1:8000
"""
import html
import logging
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from api import AggregateAPI, Ochrana, PLNA_OCHRANA, QueryError
from attack import spusti_experiment
from db import CIEL, ODDELENIA, vytvor_db

HOST, PORT = "127.0.0.1", 8000
OBRAZOK = Path(__file__).with_name("krokodil.jpg")
CONN = vytvor_db()  # in-memory SQLite; server je jednovláknový, takže je to bezpečné

APIS = {
    "bez": AggregateAPI(CONN, Ochrana()),
    "plna": AggregateAPI(CONN, PLNA_OCHRANA),
}
log = logging.getLogger("krokodily")

CSS = """
body{margin:0;font-family:Georgia,serif;background:#0f2a1d;color:#d8e8dc;line-height:1.5}
header{background:#0a1f15;padding:16px 24px;border-bottom:2px solid #2f6b47}
header h1{margin:0 0 6px;font-size:22px;color:#8fd19e}
nav a{color:#8fd19e;margin-right:16px;text-decoration:none}
nav a:hover{text-decoration:underline}
main{max-width:760px;margin:24px auto;padding:0 16px}
img.hero{width:100%;max-height:260px;object-fit:cover;border:1px solid #2f6b47}
input,select,button{background:#173d2a;color:#d8e8dc;border:1px solid #2f6b47;padding:6px 10px;font:inherit}
button{background:#2f6b47;cursor:pointer}
table{width:100%;border-collapse:collapse;margin-top:16px}
th,td{text-align:left;padding:6px 8px;border-bottom:1px solid #2f6b47}
th{color:#8fd19e}
.err{color:#e8a0a0}.ok{color:#8fd19e}
pre{background:#0a1f15;padding:12px;overflow-x:auto}
"""


def stranka(titulok, telo):
    return f"""<!DOCTYPE html><html lang="sk"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(titulok)} - Krokodílí ústav</title><style>{CSS}</style></head><body>
<header><h1>Krokodílí ústav</h1><nav><a href="/">Krokodíly</a>
<a href="/statistiky">Štatistiky zamestnancov</a><a href="/utok">Simulácia útoku</a></nav></header>
<main>{telo}</main></body></html>"""


def strana_krokodily(q):
    e = html.escape
    hladany = q.get("q", [""])[0][:50]
    like = "%" + hladany.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
    riadky = CONN.execute(
        "SELECT meno, druh, vek, dlzka_m, vaha_kg, vybeh FROM krokodily "
        "WHERE meno LIKE ? ESCAPE '\\' OR druh LIKE ? ESCAPE '\\' ORDER BY meno",
        (like, like),
    ).fetchall()
    telo_tab = "".join(
        "<tr>" + "".join(f"<td>{e(str(c))}</td>" for c in r) + "</tr>" for r in riadky
    ) or '<tr><td colspan="6">Nič sa nenašlo.</td></tr>'
    return stranka("Krokodíly", f"""
<img class="hero" src="/krokodil.jpg" alt="Krokodíl">
<h2>Prehľadávanie krokodílov</h2>
<form method="get" action="/"><input name="q" value="{e(hladany)}" maxlength="50"
placeholder="meno alebo druh"> <button>Hľadať</button></form>
<table><tr><th>Meno</th><th>Druh</th><th>Vek</th><th>Dĺžka (m)</th><th>Váha (kg)</th><th>Výbeh</th></tr>
{telo_tab}</table>""")


def strana_statistiky(q):
    e = html.escape
    rezim = q.get("rezim", ["bez"])[0]
    if rezim not in APIS:
        rezim = "bez"
    odpoved = ""
    if "funkcia" in q:
        def cislo(nazov):
            hodnota = q.get(nazov, [""])[0].strip()
            return int(hodnota) if hodnota.isdigit() and len(hodnota) <= 3 else None
        try:
            odd = q.get("oddelenie", [""])[0] or None
            vysledok = APIS[rezim].query(q["funkcia"][0], odd, cislo("vek_od"), cislo("vek_do"))
            odpoved = f'<p class="ok">Výsledok: <b>{e(str(vysledok))}</b></p>'
        except QueryError as ex:
            odpoved = f'<p class="err">Zamietnuté: {e(str(ex))}</p>'
    odd_opts = '<option value="">všetky</option>' + "".join(
        f"<option>{e(o)}</option>" for o in ODDELENIA
    )

    def sel(v):
        return " selected" if rezim == v else ""

    return stranka("Štatistiky", f"""
<h2>Štatistiky zamestnancov</h2>
<p>Povolené sú len agregácie. Priamy dotaz na plat je zakázaný.</p>
<form method="get" action="/statistiky">
<select name="funkcia"><option value="count">Počet</option><option value="avg">Priemerný plat</option>
<option value="sum">Súčet platov</option><option value="plat">Plat (zakázané)</option></select>
<select name="oddelenie">{odd_opts}</select>
vek od <input name="vek_od" size="3" maxlength="3"> do <input name="vek_do" size="3" maxlength="3">
<select name="rezim"><option value="bez"{sel("bez")}>Bez ochrany</option>
<option value="plna"{sel("plna")}>S ochranou</option></select>
<button>Spýtať sa</button></form>{odpoved}""")


def strana_utok():
    e = html.escape
    bloky = []
    for nazov, v in spusti_experiment():
        kroky = "\n".join(
            f"{popis}\n    -> {odp if chyba is None else 'ZAMIETNUTÉ: ' + chyba}"
            for popis, odp, chyba in v.kroky
        )
        odhad = f"\nVypočítaný plat: {v.odhad:.0f} € (skutočný: {v.skutocny} €)" if v.odhad is not None else ""
        bloky.append(f"<h3>{e(nazov)}</h3><pre>{e(kroky + odhad)}\n{e(v.verdikt)}</pre>")
    return stranka("Simulácia útoku", f"""
<h2>Simulácia inferenčného útoku</h2>
<p>Cieľ: {e(CIEL['meno'])} ({e(CIEL['oddelenie'])}, {CIEL['vek']} rokov).
Útočník odčíta dva povolené súčty a získa plat jednej osoby.</p>{''.join(bloky)}""")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlparse(self.path)
        q = parse_qs(url.query)
        try:
            typ = "text/html; charset=utf-8"
            if url.path == "/":
                telo = strana_krokodily(q).encode("utf-8")
            elif url.path == "/statistiky":
                telo = strana_statistiky(q).encode("utf-8")
            elif url.path == "/utok":
                telo = strana_utok().encode("utf-8")
            elif url.path == "/krokodil.jpg" and OBRAZOK.is_file():
                telo, typ = OBRAZOK.read_bytes(), "image/jpeg"
            else:
                return self._odpoved(404, "Nenájdené".encode(), "text/plain; charset=utf-8")
            self._odpoved(200, telo, typ)
        except Exception:
            log.exception("Chyba pri spracovaní požiadavky")
            self._odpoved(500, "Interná chyba".encode(), "text/plain; charset=utf-8")

    def _odpoved(self, kod, telo, typ):
        self.send_response(kod)
        self.send_header("Content-Type", typ)
        self.send_header("Content-Length", str(len(telo)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(telo)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    print(f"Server beží na http://{HOST}:{PORT}")
    HTTPServer((HOST, PORT), Handler).serve_forever()
