"""Riduce le recensioni ai totali dell'inchiesta, in risultati/airlines.json.

Il file non contiene recensioni, utenti o nomi di compagnie.

Uso:
    python -m airlines.analisi --db FILE
"""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from . import dati

RADICE = Path(__file__).resolve().parent.parent
RISULTATI = RADICE / "risultati" / "airlines.json"

PRIMA, DOPO = 2019, 2022  # ultimo anno prima della pandemia e ultimo anno completo
# I viaggi del 2019 hanno avuto anni per essere recensiti, quelli del 2023 pochi mesi. Per confrontarli si contano
# solo i viaggi di gennaio-aprile recensiti entro maggio dello stesso anno.
ULTIMO_VIAGGIO, ENTRO = 4, 5
CONFRONTI = {"prima": ((2016, 2017), (2018, 2019)), "pandemia": ((2018, 2019), (2021, 2022, 2023))}
MINIMO = 50  # sotto questa soglia un numero potrebbe descrivere poche persone


def negativa(stelle):
    return stelle <= 2


def positiva(stelle):
    return stelle >= 4


def tondo(valore, decimali=1):
    return round(float(valore), decimali)


def quota(stelle):
    """Recensioni negative ogni 100."""
    stelle = list(stelle)
    return 100 * sum(map(negativa, stelle)) / len(stelle) if len(stelle) >= MINIMO else None


def conta(recensioni):
    """[negative, da 3 stelle, positive]"""
    stelle = Counter(r.stelle for r in recensioni)
    return [stelle[1] + stelle[2], stelle[3], stelle[4] + stelle[5]]


def restano(prima, dopo):
    """Quante recensioni restano ogni 100 di prima: [negative, positive]."""
    a, b = conta(prima), conta(dopo)
    return [tondo(100 * b[i] / a[i], 2) if a[i] >= MINIMO else None for i in (0, 2)]


def stesso_tempo(recensioni):
    """Viaggi di inizio 2019 e di inizio 2023, con lo stesso tempo per scriverne."""
    lati = [[r for r in recensioni if r.anno == anno and r.mese and r.mese <= ULTIMO_VIAGGIO
             and r.scritta and r.scritta <= 12 * anno + ENTRO] for anno in (PRIMA, dati.ULTIMO_ANNO)]
    return restano(*lati)


def stesse_persone(recensioni, prima, dopo):
    """Negative ogni 100 nei due periodi: tutte le recensioni e solo chi ha scritto in entrambi.

    Ogni persona conta uno, qualunque sia il numero delle sue recensioni. Il margine riguarda la sua differenza.
    """
    lati = [[r for r in recensioni if r.anno in anni] for anni in (prima, dopo)]
    persone = [defaultdict(list), defaultdict(list)]
    for lato, gruppo in zip(lati, persone, strict=True):
        for r in lato:
            if r.utente:
                gruppo[r.utente].append(negativa(r.stelle))
    entrambe = sorted(persone[0].keys() & persone[1].keys())
    medie = 100 * np.array([[np.mean(gruppo[p]) for gruppo in persone] for p in entrambe]).reshape(-1, 2)
    differenza = medie[:, 1] - medie[:, 0]
    return {"persone": len(entrambe), "tutti": [tondo(quota(r.stelle for r in lato)) for lato in lati],
            "stesse": [tondo(x) for x in medie.mean(axis=0)],
            "margine": tondo(1.96 * differenza.std() / len(differenza) ** .5)}


def senza_rimborsi(recensioni):
    """Per anno, in inglese: [anno, recensioni, quante ne parlano ogni 100, negative, negative tra le altre]."""
    righe = []
    for anno in range(dati.PRIMO_ANNO, dati.ULTIMO_ANNO + 1):
        scelte = [r for r in recensioni if r.anno == anno and r.rimborsi is not None]
        altre = [r.stelle for r in scelte if not r.rimborsi]
        righe.append([anno, len(scelte), tondo(100 * (1 - len(altre) / len(scelte))),
                      tondo(quota(r.stelle for r in scelte), 2), tondo(quota(altre), 2)])
    return righe


def margine(recensioni, prove=1000):
    """Intervallo al 95%, estraendo a caso le persone: una sola può scrivere molte recensioni."""
    persone = defaultdict(lambda: [0, 0])
    for i, r in enumerate(recensioni):
        persona = persone[r.utente or i]
        persona[0] += negativa(r.stelle)
        persona[1] += 1
    valori = np.array(list(persone.values()))
    caso = np.random.default_rng(1)
    somme = [valori[caso.integers(0, len(valori), len(valori))].sum(axis=0) for _ in range(prove)]
    return [tondo(x) for x in np.percentile([100 * n / t for n, t in somme], [2.5, 97.5])]


def tenuta(recensioni, altrove):
    """Lo stesso confronto cambiando il modo di contare: [prova, negative 2019, negative 2022]."""
    lati = [[r for r in recensioni if r.anno == anno] for anno in (PRIMA, DOPO)]
    per_compagnia = [Counter(r.compagnia for r in lato) for lato in lati]
    presenti = {c for c, n in per_compagnia[0].items() if min(n, per_compagnia[1][c]) >= 20}

    def una_per_persona(lato):
        viste = {}
        for i, r in enumerate(lato):
            viste.setdefault(r.utente or i, r)
        return viste.values()

    prove = {
        "Tutte le recensioni": [[r.stelle for r in lato] for lato in lati],
        "Ogni persona conta una volta l'anno": [[r.stelle for r in una_per_persona(lato)] for lato in lati],
        "Solo compagnie presenti in entrambi gli anni": [[r.stelle for r in lato if r.compagnia in presenti]
                                                         for lato in lati],
        "Solo recensioni non in inglese": [[r.stelle for r in lato if r.lingua != "English"] for lato in lati],
        "Le compagnie escluse, nelle lingue complete": [[s for s, anno in altrove if anno == a]
                                                        for a in (PRIMA, DOPO)],
    }
    return [[nome, *(None if (q := quota(lato)) is None else tondo(q) for lato in valori)]
            for nome, valori in prove.items()]


def analizza(database, cartella_config):
    raccolta, recensioni, altrove = dati.leggi(database, dati.leggi_rimborsi(cartella_config))
    per_anno = {anno: [r for r in recensioni if r.anno == anno]
                for anno in range(dati.PRIMO_ANNO, dati.ULTIMO_ANNO + 1)}
    return {
        "raccolta": raccolta,
        "recensioni": len(recensioni),
        "anni": [[anno, *conta(lato)] for anno, lato in per_anno.items()],
        "restano": restano(per_anno[PRIMA], per_anno[DOPO]),
        "stesso_tempo": stesso_tempo(recensioni),
        "persone": {nome: stesse_persone(recensioni, *periodi) for nome, periodi in CONFRONTI.items()},
        "rimborsi": senza_rimborsi(recensioni),
        "margini": {str(anno): margine(per_anno[anno]) for anno in (PRIMA, DOPO)},
        "tenuta": tenuta(recensioni, altrove),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", type=Path, required=True, help="database SQLite")
    parser.add_argument("--config", type=Path, default=RADICE / "config")
    parser.add_argument("--out", type=Path, default=RISULTATI)
    args = parser.parse_args()
    if not args.db.is_file():
        parser.error(f"{args.db} non esiste")
    risultati = analizza(args.db, args.config)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(risultati, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"Creato {args.out}: {risultati['recensioni']} recensioni ridotte a "
          f"{args.out.stat().st_size / 1e3:.0f} KB di totali")


if __name__ == "__main__":
    main()
