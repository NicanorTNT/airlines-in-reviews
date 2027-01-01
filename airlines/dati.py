"""Legge dal database le recensioni delle compagnie raccolte per intero.

Il database SQLite ha due tabelle, `compagnie` e `recensioni`. Ogni recensione compare una volta sola: la colonna
`copie` dice quante altre volte era stata raccolta.
"""
import csv
import re
import sqlite3
from pathlib import Path
from typing import NamedTuple

# Le compagnie più grandi sono state raccolte per stelle e per rotta, e alcune parti mancano: il loro voto è falsato.
# Restano quelle con quasi tutte le recensioni che TripAdvisor dichiarava. Il massimo lascia spazio alle recensioni
# arrivate dopo aver letto il totale.
COPERTURA = (0.95, 1.10)
PRIMO_ANNO, ULTIMO_ANNO = 2016, 2023
MINIMO_TESTO = 40  # caratteri: un testo più breve non dice di che cosa parla


class Recensione(NamedTuple):
    compagnia: int
    utente: str | None
    lingua: str
    stelle: int
    anno: int
    mese: int | None
    scritta: int | None  # mesi dall'anno zero, per confrontare le date
    rimborsi: bool | None  # parla di rimborsi, cancellazioni o Covid; None se non è in inglese o è troppo breve


def leggi_rimborsi(cartella):
    with open(Path(cartella) / "rimborsi.csv", encoding="utf-8", newline="") as f:
        return re.compile("|".join(r["espressione"] for r in csv.DictReader(f)))


def apri(database):
    # Sola lettura: il database originale non può essere modificato per errore.
    return sqlite3.connect(f"{Path(database).resolve().as_uri()}?mode=ro&immutable=1", uri=True)


def compagnie_complete(connessione):
    raccolte = connessione.execute(
        "SELECT c.id, c.dichiarate, COUNT(*) FROM compagnie c JOIN recensioni r ON r.compagnia_id = c.id GROUP BY c.id")
    minimo, massimo = COPERTURA
    return {id_ for id_, dichiarate, n in raccolte if dichiarate and minimo <= n / dichiarate <= massimo}


def leggi(database, espressione):
    """Restituisce (totali della raccolta, [Recensione], [(stelle, anno)] delle compagnie escluse)."""
    connessione = apri(database)
    try:
        complete = compagnie_complete(connessione)
        righe, uniche = connessione.execute("SELECT SUM(1 + copie), COUNT(*) FROM recensioni").fetchone()
        raccolta = {"righe": righe, "uniche": uniche, "compagnie": len(complete),
                    "compagnie_raccolte": connessione.execute("SELECT COUNT(*) FROM compagnie").fetchone()[0]}
        recensioni = []
        for compagnia, utente, lingua, stelle, anno, mese, anno_r, mese_r, titolo, testo in connessione.execute(
                "SELECT compagnia_id, utente, lingua, stelle, anno_viaggio, mese_viaggio, anno_recensione, "
                "mese_recensione, titolo, testo FROM recensioni WHERE anno_viaggio BETWEEN ? AND ? ORDER BY id",
                (PRIMO_ANNO, ULTIMO_ANNO)):
            if compagnia not in complete:
                continue
            rimborsi = None
            if lingua == "English" and len(testo) >= MINIMO_TESTO:
                rimborsi = bool(espressione.search(f"{titolo} {testo}".lower()))
            scritta = 12 * anno_r + mese_r if mese_r else None
            recensioni.append(Recensione(compagnia, utente, lingua, stelle, anno, mese, scritta, rimborsi))
        # Controllo: le lingue raccolte per intero delle compagnie escluse.
        altrove = [r[1:] for r in connessione.execute(
            "SELECT compagnia_id, stelle, anno_viaggio FROM recensioni WHERE lingua_completa = 1 "
            "AND anno_viaggio BETWEEN ? AND ?", (PRIMO_ANNO, ULTIMO_ANNO)) if r[0] not in complete]
    finally:
        connessione.close()
    return raccolta, recensioni, altrove
