"""Crea un database di compagnie, utenti e recensioni inventati, in esempio/dati/recensioni.db.

Uso:
    python esempio/genera_dati.py

Serve a provare il codice senza distribuire recensioni reali. Ha la stessa struttura di quello vero e contiene
apposta, in numero noto, copie, recensioni fuori periodo e una compagnia raccolta solo in parte: così i test li
controllano.
"""
import random
import sqlite3
from pathlib import Path

DATABASE = Path(__file__).resolve().parent / "dati" / "recensioni.db"

COMPAGNIE = ["Aerolinee Segnaposto", "Voli di Prova", "Ipotesi Airways", "Prototipo Air", "Collaudo Jet"]
PARZIALE = "Compagnia Raccolta a Metà"
VIAGGIATORI = 6000
COPIE = 12
FUORI_PERIODO = [(2015, 8), (None, None)]
PESO_ANNI = {2016: 15, 2017: 18, 2018: 22, 2019: 20, 2020: 6, 2021: 5, 2022: 9, 2023: 5}
TESTI = {"English": ["Invented review written only to test the code.", "Invented review about a refund, only a test."],
         "Italian": ["Recensione inventata, scritta solo per provare il codice."],
         "French": ["Avis inventé, écrit uniquement pour essayer le code."]}


def genera(percorso):
    caso = random.Random(42)
    percorso = Path(percorso)
    percorso.parent.mkdir(parents=True, exist_ok=True)
    percorso.unlink(missing_ok=True)

    recensioni = []

    def aggiungi(compagnia, utente, anno, mese, lingua="English", stelle=3, copie=0):
        recensioni.append((compagnia, utente, lingua, stelle, anno, mese, anno, mese, "Titolo inventato",
                           caso.choice(TESTI[lingua]), 1, copie))

    for v in range(VIAGGIATORI):
        lingua = caso.choices(list(TESTI), [60, 25, 15])[0]
        for anno in caso.choices(list(PESO_ANNI), PESO_ANNI.values(), k=caso.choice([1, 1, 2, 3])):
            mese = caso.randint(1, 5 if anno == 2023 else 12)
            pesi = [2, 1, 2, 3, 3] if anno < 2020 else [6, 2, 1, 1, 1]
            aggiungi(caso.randint(1, len(COMPAGNIE)), f"utente_inventato_{v:04d}", anno, mese, lingua,
                     caso.choices(range(1, 6), pesi)[0])
    aggiungi(1, "utente_inventato_copiato", 2018, 5, copie=COPIE)
    for anno, mese in FUORI_PERIODO:
        aggiungi(1, "utente_inventato_fuori", anno, mese)
    parziale = len(COMPAGNIE) + 1
    for anno in (2019, 2022):
        for _ in range(60):
            aggiungi(parziale, "utente_inventato_parziale", anno, 5, stelle=5)

    raccolte = [sum(r[0] == i for r in recensioni) for i in range(1, parziale + 1)]
    dichiarate = raccolte[:-1] + [2 * raccolte[-1]]
    connessione = sqlite3.connect(percorso)
    try:
        connessione.execute("CREATE TABLE compagnie (id INTEGER PRIMARY KEY, nome TEXT, dichiarate INTEGER)")
        connessione.execute("CREATE TABLE recensioni (id INTEGER PRIMARY KEY, compagnia_id INTEGER, utente TEXT, "
                            "lingua TEXT, stelle INTEGER, anno_viaggio INTEGER, mese_viaggio INTEGER, "
                            "anno_recensione INTEGER, mese_recensione INTEGER, titolo TEXT, testo TEXT, "
                            "lingua_completa INTEGER, copie INTEGER)")
        connessione.executemany("INSERT INTO compagnie VALUES (?, ?, ?)",
                                zip(range(1, parziale + 1), [*COMPAGNIE, PARZIALE], dichiarate, strict=True))
        connessione.executemany(
            "INSERT INTO recensioni (compagnia_id, utente, lingua, stelle, anno_viaggio, mese_viaggio, "
            "anno_recensione, mese_recensione, titolo, testo, lingua_completa, copie) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", recensioni)
        connessione.commit()
    finally:
        connessione.close()


if __name__ == "__main__":
    genera(DATABASE)
    print(f"Creato {DATABASE}")
