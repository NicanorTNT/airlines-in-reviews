"""Impagina l'inchiesta in un unico file HTML, senza JavaScript, a partire dai totali.

Uso:
    python -m airlines.pagina               risultati reali, in docs/index.html
    python -m airlines.pagina --esempio     dati inventati, in esempio/dati/index.html (esclusa da Git)
"""
import argparse
import json
import re
from pathlib import Path

from . import analisi, testi

RADICE = Path(__file__).resolve().parent.parent
ESEMPIO = RADICE / "esempio" / "dati"
AVVISO = '<p class="avviso"><strong>Dati inventati.</strong> Questa pagina serve solo a provare il codice.</p>'
COLONNE, FILE = 20, (10, 21.5, 33, 51.5, 63)  # venti colonne di sedili, tre da un lato del corridoio e due dall'altro
NOMI = ("scontenti", "così così", "contenti")
CLASSI = ("neg", "tre", "pos")


def rimasti(n, occupati):
    """Quali posti di un gruppo di `n` restano occupati: sparsi, ma sempre gli stessi a ogni esecuzione."""
    return set(sorted(range(n), key=lambda i: (i + 1) * 0.618034 % 1)[:occupati])


def cabina(anno, prima, adesso):
    """Un aereo da cento posti visto dall'alto. I contenti siedono davanti, gli scontenti in fondo."""
    posti = []
    for i in (2, 1, 0):
        restano = rimasti(prima[i], adesso[i])
        posti += [CLASSI[i] if n in restano else f"{CLASSI[i]} via" for n in range(prima[i])]
    sedili = "".join(
        f'<use href="#posto" x="{67 + 12.6 * (n // 5):.1f}" y="{FILE[n % 5]}" class="{classe}"'
        + (f' style="--n:{n * 37 % 100}"' if "via" in classe else "") + "/>"
        for n, classe in enumerate(posti))
    vuoti = 100 - sum(adesso)
    voci = [(CLASSI[i], adesso[i], NOMI[i]) for i in (2, 1, 0)] + ([("vuoto", vuoti, "posti vuoti")] if vuoti else [])
    legenda = "".join(f'<li class="{classe}"><b>{n}</b> {nome}</li>' for classe, n, nome in voci)
    return (f'<div class="volo"><h2>Viaggi del {anno}</h2><ul>{legenda}</ul>'
            '<svg viewBox="0 0 330 84" aria-hidden="true"><path class="fusoliera" '
            'd="M331 3H64C30 3 3 22 3 42s27 39 61 39h267"/>'
            '<path class="vetri" d="M20 41V29q5-7 12-10l3 4q-6 3-7 8v10zM20 43v12q5 7 12 10l3-4q-6-3-7-8V43z"/>'
            f"{sedili}</svg></div>")


def cabine(risultati):
    prima, dopo = testi.sedili(risultati)
    return cabina(analisi.PRIMA, prima, prima) + cabina(analisi.DOPO, prima, dopo)


def finestrini(risultati):
    """Un finestrino per anno: la tendina scende quanto la quota di recensioni negative."""
    righe = "".join(f'<li style="--v:{testi.negative(r):.1f}"><i></i><b>{testi.negative(r):.0f}</b>'
                    f"<span>{r[0]}</span></li>" for r in risultati["anni"])
    return f'<ol class="finestrini">{righe}</ol>'


def traffico(risultati):
    neg, pos = risultati["stesso_tempo"]
    voci = (("Traffico aereo", testi.TRAFFICO, "volo"), ("Recensioni negative", neg, "neg"),
            ("Recensioni positive", pos, "pos"))
    righe = "".join(f'<li class="{classe}"><span>{nome}</span><b>{v or 0:.0f}</b><i style="--v:{v or 0}"></i></li>'
                    for nome, v, classe in voci)
    return f'<ul class="restano">{righe}</ul>'


def tratto(nome, da, a):
    return (f'<li><span>{nome}</span><div style="--a:{da};--b:{a}"><i class="filo"></i><i class="da"></i>'
            f'<i class="a"></i><b class="da">{da:.0f}</b><b class="a">{a:.0f}</b></div></li>')


def persone(risultati):
    gruppi = []
    for chiave, titolo in (("prima", "Dal 2016-2017 al 2018-2019"), ("pandemia", "Dal 2018-2019 al 2021-2023")):
        r = risultati["persone"][chiave]
        gruppi.append(f'<h3>{titolo}</h3><ul class="tratti">{tratto("Tutte le recensioni", *r["tutti"])}'
                      f'{tratto("Le stesse persone", *r["stesse"])}</ul>')
    return "".join(gruppi)


def linee(risultati):
    """Negative ogni 100 in inglese, per anno: tutte e senza quelle su rimborsi, cancellazioni o Covid."""
    righe = risultati["rimborsi"]
    passo = 100 / (len(righe) - 1)

    def punti(colonna):
        return " ".join(f"{i * passo:.2f},{100 - r[colonna]:.1f}" for i, r in enumerate(righe))

    griglia = "".join(f'<li style="--y:{y}">{y}</li>' for y in (0, 25, 50, 75))
    anni = "".join(f"<li>{r[0]}</li>" for r in righe)
    cime = "".join(f'<b class="{classe}" style="--y:{r[colonna]};--x:{i * passo:.2f}">{r[colonna]:.0f}</b>'
                   for i, r in enumerate(righe) if r[0] in (2016, 2019, 2022)
                   for colonna, classe in ((3, "tutte"), (4, "senza")))
    return ('<ul class="chiave"><li class="tutte">Tutte</li><li class="senza">Senza rimborsi, cancellazioni e Covid'
            f'</li></ul><div class="linee"><ul class="griglia" aria-hidden="true">{griglia}</ul>'
            '<svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">'
            f'<polyline class="tutte" points="{punti(3)}"/><polyline class="senza" points="{punti(4)}"/></svg>{cime}'
            f'</div><ol class="anni">{anni}</ol>')


def crea(risultati, esempio=False):
    web = RADICE / "web"
    raccolta = risultati["raccolta"]
    parti = {
        "__CSS__": (web / "stile.css").read_text(encoding="utf-8"),
        "__AVVISO__": AVVISO if esempio else "",
        "__CABINE__": cabine(risultati),
        "__FINESTRINI__": finestrini(risultati),
        "__RESTANO__": traffico(risultati),
        "__STESSE__": persone(risultati),
        "__LINEE__": linee(risultati),
        "__RECENSIONI__": testi.intero(risultati["recensioni"]),
        "__COMPAGNIE__": testi.intero(raccolta["compagnie"]),
        **(testi.frasi_esempio if esempio else testi.frasi)(risultati),
    }
    pagina = riempi((web / "template.html").read_text(encoding="utf-8"), parti)
    return re.sub(r"(?<=\w)'", "’", pagina)  # apostrofi tipografici


def riempi(modello, parti):
    """Sostituisce i segnaposto in un solo passaggio, senza toccare i testi appena inseriti."""
    presenti = set(re.findall(r"__[A-Z]+__", modello))
    if presenti != parti.keys():
        raise ValueError(f"segnaposto non corrispondenti: {sorted(presenti ^ parti.keys())}")
    return re.sub(r"__[A-Z]+__", lambda m: parti[m.group()], modello)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--esempio", action="store_true", help="usa il database di esempio/genera_dati.py")
    args = parser.parse_args()
    if args.esempio:
        database, uscita = ESEMPIO / "recensioni.db", ESEMPIO / "index.html"
        if not database.is_file():
            parser.error("prima va eseguito: python esempio/genera_dati.py")
        risultati = analisi.analizza(database, RADICE / "config")
    else:
        uscita = RADICE / "docs" / "index.html"
        risultati = json.loads(analisi.RISULTATI.read_text(encoding="utf-8"))
    uscita.parent.mkdir(parents=True, exist_ok=True)
    uscita.write_text(crea(risultati, args.esempio), encoding="utf-8", newline="\n")
    print(f"Creato {uscita} ({uscita.stat().st_size / 1e3:.0f} KB)")


if __name__ == "__main__":
    main()
