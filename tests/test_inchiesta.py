import copy
import json
import re

import genera_dati
import pytest

from airlines import analisi, dati, pagina, testi

CONFIG = pagina.RADICE / "config"


@pytest.fixture(scope="module")
def database(tmp_path_factory):
    percorso = tmp_path_factory.mktemp("esempio") / "recensioni.db"
    genera_dati.genera(percorso)
    return percorso


@pytest.fixture(scope="module")
def letti(database):
    return dati.leggi(database, dati.leggi_rimborsi(CONFIG))


@pytest.fixture(scope="module")
def reali():
    return json.loads(analisi.RISULTATI.read_text(encoding="utf-8"))


def recensioni(n, **campi):
    base = {"compagnia": 1, "utente": None, "lingua": "English", "stelle": 5, "anno": 2019, "mese": 2,
            "scritta": 12 * 2019 + 3, "rimborsi": False}
    return [dati.Recensione(**base | campi) for _ in range(n)]


def test_lettura(letti):
    raccolta, lette, altrove = letti
    assert raccolta["righe"] - raccolta["uniche"] == genera_dati.COPIE
    assert (raccolta["compagnie"], raccolta["compagnie_raccolte"]) == (5, 6)
    utenti = [r.utente for r in lette]
    assert utenti.count("utente_inventato_copiato") == 1
    assert not {"utente_inventato_fuori", "utente_inventato_parziale"} & set(utenti)
    assert altrove == [(5, 2019)] * 60 + [(5, 2022)] * 60
    assert all((r.rimborsi is None) == (r.lingua != "English") for r in lette)


def test_il_database_non_viene_modificato(database):
    prima = database.read_bytes()
    dati.leggi(database, dati.leggi_rimborsi(CONFIG))
    assert database.read_bytes() == prima
    assert [f.name for f in database.parent.iterdir()] == [database.name]


@pytest.mark.parametrize(("testo", "atteso"), [
    ("still waiting for my refund", True), ("they cancelled the flight", True), ("covid rules", True),
    ("i got travel credits", True), ("the credit card machine", True), ("great crew and food", False),
    ("incredible service", False),
])
def test_parole_sui_rimborsi(testo, atteso):
    assert bool(dati.leggi_rimborsi(CONFIG).search(testo)) == atteso


def test_restano():
    prima = recensioni(100, stelle=1) + recensioni(200)
    assert analisi.restano(prima, recensioni(50, stelle=2) + recensioni(20, stelle=4)) == [50, 10]
    assert analisi.restano(recensioni(10), recensioni(10)) == [None, None]  # troppo poche per dirlo


def test_stesso_tempo_per_scrivere():
    scritte = 12 * 2023 + 5
    prima = recensioni(100) + recensioni(100, stelle=1)
    tardi = recensioni(70, scritta=12 * 2021) + recensioni(70, mese=8)  # raccontate dopo, o viaggi estivi
    dopo = recensioni(25, anno=2023, scritta=scritte) + recensioni(50, anno=2023, scritta=scritte, stelle=2)
    assert analisi.stesso_tempo(prima + tardi + dopo) == [50, 25]


def test_stesse_persone():
    fedeli = [r for i in range(30) for r in recensioni(1, utente=f"f{i}") + recensioni(3, utente=f"f{i}", anno=2022)]
    nuovi = recensioni(90, utente="n", anno=2022, stelle=1)
    r = analisi.stesse_persone(fedeli + recensioni(30) + nuovi, (2019,), (2022,))
    assert (r["persone"], r["stesse"], r["tutti"]) == (30, [0, 0], [0, 50])


def test_sedili(reali):
    prima, dopo = testi.sedili(reali)
    assert sum(prima) == 100 and all(b <= a for a, b in zip(prima, dopo, strict=True))
    disegno = pagina.cabina(2022, prima, dopo)
    assert disegno.count("<use") == 100 and disegno.count(" via") == 100 - sum(dopo)


def test_risultati(reali):
    assert sum(sum(riga[1:]) for riga in reali["anni"]) == reali["recensioni"]
    assert min(n for riga in reali["anni"] for n in riga[1:]) >= analisi.MINIMO
    assert reali["persone"]["pandemia"]["persone"] >= analisi.MINIMO
    assert all(dopo > prima + 30 for _, prima, dopo in reali["tenuta"])
    assert max(b - a for a, b in reali["margini"].values()) < 2


def test_solo_totali(reali):
    """Nei risultati ci sono solo numeri e le etichette scritte nel codice."""
    chiavi = {"raccolta", "recensioni", "anni", "restano", "stesso_tempo", "persone", "rimborsi", "margini", "tenuta"}
    assert reali.keys() == chiavi
    senza_prove = {k: v for k, v in reali.items() if k != "tenuta"}
    assert not re.search(r': "|\[\s*"', json.dumps(senza_prove))


def test_pagina_pubblicata_aggiornata(reali):
    scritta = (pagina.RADICE / "docs" / "index.html").read_text(encoding="utf-8")
    assert scritta == pagina.crea(reali), "rigenera la pagina con: python -m airlines.pagina"
    assert not re.search(r'<script|<link(?! rel="icon" type="image/svg\+xml" href="data:)|src=|@import|url\(', scritta)


def test_esempio(database):
    risultati = analisi.analizza(database, CONFIG)
    prova = pagina.crea(risultati, esempio=True)
    assert "Dati inventati" in prova and not re.search(r"__[A-Z]+__", prova)
    for vietato in ("utente_", "Segnaposto", "Titolo inventato", "Invented review"):
        assert vietato not in prova + json.dumps(risultati, ensure_ascii=False)


@pytest.mark.parametrize(("chiave", "valore", "messaggio"), [
    ("restano", [90, 60], "si dimezzano"),
    ("stesso_tempo", [90, 80], "parità di tempo"),
    ("margini", {"2019": [30, 40], "2022": [35, 45]}, "caso"),
])
def test_una_conclusione_falsa_ferma_la_pagina(reali, chiave, valore, messaggio):
    with pytest.raises(ValueError, match=messaggio):
        testi.frasi(copy.deepcopy(reali) | {chiave: valore})


def test_riempi_non_tocca_i_testi_inseriti():
    assert pagina.riempi("__A__ __B__", {"__A__": "scrivo __B__", "__B__": "fine"}) == "scrivo __B__ fine"
    with pytest.raises(ValueError, match="__B__"):
        pagina.riempi("__A__ __B__", {"__A__": ""})
