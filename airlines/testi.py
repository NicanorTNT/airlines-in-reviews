"""Frasi dell'inchiesta. I numeri vengono dai risultati; `verifica` ferma tutto se una conclusione non è più vera."""

# Traffico aereo mondiale nel 2023 ogni 100 passeggeri-chilometro del 2019. Dato IATA: il link è nella pagina.
TRAFFICO = 94.1

SEGNAPOSTO = ("__SOMMARIO__", "__CABINA__", "__INDIZIO__", "__TRAFFICO__", "__CONTI__", "__PERSONE__", "__PRIMA__",
              "__RIMBORSI__", "__SENZA__", "__VERDETTO__", "__DUBBIO__")


def verifica(condizione, conclusione):
    if not condizione:
        raise ValueError(f"i dati non confermano più «{conclusione}»: aggiorna testi.py")


def intero(n):
    return f"{n:,.0f}".replace(",", ".")


def virgola(x):
    return f"{x:.1f}".replace(".", ",")


def negative(riga):
    """Negative ogni 100, da [anno, negative, da 3 stelle, positive]."""
    return 100 * riga[1] / sum(riga[1:])


def frasi(r):
    anni = {riga[0]: riga for riga in r["anni"]}
    q = {anno: negative(riga) for anno, riga in anni.items()}
    restano_neg, restano_pos = r["restano"]
    verifica(restano_pos < 15 and 45 < restano_neg < 55, "le positive quasi spariscono, le negative si dimezzano")
    verifica(q[2016] < q[2017] < q[2018] < q[2019] < 40, "prima della pandemia le negative crescono piano")
    verifica(min(q[a] for a in (2021, 2022, 2023)) > 70, "dal 2021 oltre 7 recensioni su 10 sono negative")
    verifica(r["margini"]["2022"][0] > r["margini"]["2019"][1] + 30, "il salto non è un caso")

    tempo_neg, tempo_pos = r["stesso_tempo"]
    verifica(tempo_pos < 20 and 50 < tempo_neg < 70, "a parità di tempo il divario resta")
    verifica(TRAFFICO > 90, "nel 2023 si vola quasi come nel 2019")

    p, calma = r["persone"]["pandemia"], r["persone"]["prima"]
    salto_tutti, salto_stesse = (p[k][1] - p[k][0] for k in ("tutti", "stesse"))
    verifica(salto_stesse - p["margine"] > 5, "anche le stesse persone sono più severe")
    verifica(3 * salto_stesse < salto_tutti, "le stesse persone cambiano meno di un terzo")
    verifica(calma["stesse"][1] - calma["stesse"][0] < 2 and calma["tutti"][1] - calma["tutti"][0] > 8,
             "già prima della pandemia cambiava chi scrive")

    rimborsi = {riga[0]: riga[2:] for riga in r["rimborsi"]}
    verifica(rimborsi[2021][0] > 2.5 * rimborsi[2019][0], "nel 2021 si parla molto più di rimborsi")
    verifica(rimborsi[2022][2] - rimborsi[2019][2] > 30, "le negative salgono anche senza i rimborsi")
    verifica(rimborsi[2022][1] - rimborsi[2022][2] < 12, "togliere i rimborsi cambia poco")

    return dict(zip(SEGNAPOSTO, (
        f"Nel 2019 una recensione su tre sulle compagnie aeree era negativa. Nel 2022 sono quasi tre su quattro. "
        f"Ho cercato il motivo in {intero(r['recensioni'])} recensioni.",
        f"Ogni posto vale una recensione su cento del 2019. Nel 2022 i contenti sono scesi da "
        f"{sedili(r)[0][2]} a {sedili(r)[1][2]}, gli scontenti da {sedili(r)[0][0]} a {sedili(r)[1][0]}.",
        f"Le recensioni da una o due stelle erano {q[2016]:.0f} su 100 nel 2016 e {q[2019]:.0f} nel 2019. Nel 2021 "
        f"arrivano a {q[2021]:.0f}, e due anni dopo sono ancora {q[2023]:.0f}. Letta così, volare è diventato un "
        "disastro.",
        f"Nel 2023 il traffico aereo mondiale è tornato al {virgola(TRAFFICO)}% del 2019. Se fosse solo peggiorato il "
        "servizio, le recensioni dovrebbero essere quasi altrettante, con meno stelle.",
        f"Invece mancano i contenti. Ogni 100 recensioni positive del 2019 ne restano {tempo_pos:.0f}, ogni 100 "
        f"negative {tempo_neg:.0f}. Anche le lamentele sono diminuite: sono aumentate solo in proporzione.",
        f"{intero(p['persone'])} persone hanno recensito un volo sia nel 2018-2019 sia nel 2021-2023. Sono "
        f"diventate più severe: davano un voto negativo {p['stesse'][0]:.0f} volte su 100, ora {p['stesse'][1]:.0f}. "
        f"Ma nel totale delle recensioni si passa da {p['tutti'][0]:.0f} a {p['tutti'][1]:.0f}.",
        f"Succedeva già prima della pandemia, in piccolo. Tra il 2016-2017 e il 2018-2019 le negative salgono da "
        f"{calma['tutti'][0]:.0f} a {calma['tutti'][1]:.0f}, mentre chi ha scritto in entrambi i periodi resta fermo "
        f"a {calma['stesse'][1]:.0f}.",
        f"I voli cancellati e i rimborsi mai arrivati hanno fatto arrabbiare molti. Tra le recensioni in inglese "
        f"quelle che parlano di rimborsi, cancellazioni o Covid erano {rimborsi[2019][0]:.0f} su 100 nel 2019 e "
        f"{rimborsi[2021][0]:.0f} nel 2021.",
        f"Ho provato a toglierle tutte. Le negative salgono lo stesso, da {rimborsi[2019][2]:.0f} su 100 nel 2019 a "
        f"{rimborsi[2022][2]:.0f} nel 2022.",
        "Un po' si vola peggio, o si perdona meno. Ma soprattutto ha smesso di scrivere chi era contento.",
        "Il voto di una compagnia aerea dopo il 2020 non si può quindi confrontare con quello di prima: non lo danno "
        "le stesse persone. Perché i contenti abbiano smesso, i dati non lo dicono.",
    ), strict=True))


def frasi_esempio(_):
    """Con dati inventati non c'è nessuna conclusione da trarre."""
    return dict.fromkeys(SEGNAPOSTO, "Con i dati reali qui compare un'osservazione.")


def sedili(r):
    """Posti occupati nella cabina, uno ogni cento recensioni del 2019: due liste [negative, da 3 stelle, positive]."""
    anni = {riga[0]: riga[1:] for riga in r["anni"]}
    totale = sum(anni[2019])
    esatti = [100 * n / totale for n in anni[2019]]
    # Il 2019 deve riempire esattamente 100 posti: quelli che avanzano vanno ai resti più grandi.
    pieni = [int(x) for x in esatti]
    for i in sorted(range(3), key=lambda i: pieni[i] - esatti[i])[:100 - sum(pieni)]:
        pieni[i] += 1
    return pieni, [min(p, round(100 * n / totale)) for p, n in zip(pieni, anni[2022], strict=True)]
