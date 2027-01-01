# Si vola peggio, o ha smesso di scrivere chi era contento?

Nel 2019 una recensione TripAdvisor su tre sulle compagnie aeree era negativa. Nel 2022 sono quasi tre su quattro. Un'inchiesta in tre prove su 473.648 recensioni: un po' si vola peggio, ma soprattutto mancano i contenti.

![Due cabine da cento posti. Viaggi del 2019: 50 contenti, 15 così così, 35 scontenti. Viaggi del 2022: 5, 1 e 18, con 76 posti vuoti](docs/immagini/cabine.jpg)

La pagina è [docs/index.html](docs/index.html): un unico file, da scaricare e aprire nel browser. Funziona anche offline e senza JavaScript.

## The story, in English

Read the reviews, and flying fell apart after 2020. In 2019, 35 in every 100 airline reviews on TripAdvisor gave one or two stars. In 2022 it was 73.

I wanted to know whether flights got that much worse, or whether different people were writing. So I treated it as an investigation, with three pieces of evidence.

First, the counts. By 2023 world air traffic was back to 94% of its 2019 level. Reviews were not. For trips between January and April, 59 negative reviews were left for every 100 written in 2019, and only 13 positive ones. Complaints did not multiply. Praise disappeared.

Second, the same people. 1,687 reviewers wrote both in 2018-2019 and in 2021-2023. They did become harsher, from 25 negative reviews in 100 to 36. Over the same years the total went from 31 to 74.

Third, the obvious suspect: cancelled flights and refunds that never came. I removed every English review that mentions refunds, cancellations or Covid. The negative share still climbs from 31 to 68.

So the verdict is mixed but clear. People are somewhat less happy, and most of the collapse comes from who stopped writing. Why they stopped, these data cannot say.

The hardest part was deciding what not to use. The biggest airlines had been collected only in part, in a way that distorted their scores, so I left all of them out.

*The page shows totals only: no reviews, no users and no airline names.*

## Risultati

Una recensione è negativa se dà 1 o 2 stelle, positiva se ne dà 4 o 5.

- **I contenti sono spariti, gli scontenti si sono dimezzati.** Ogni 100 recensioni positive sui viaggi del 2019 ce ne sono 11 su quelli del 2022. Ogni 100 negative ce ne sono 51.
- **Gli aerei si sono riempiti, le recensioni no.** Nel 2023 il traffico aereo mondiale è al 94,1% del 2019, secondo la [IATA](https://www.iata.org/en/iata-repository/publications/economic-reports/air-passenger-market-analysis-december-2023). Ma sui viaggi di gennaio-aprile, a parità di tempo per scriverne, restano 59 recensioni negative e 13 positive ogni 100.
- **Le stesse persone cambiano molto meno.** Chi ha scritto sia nel 2018-2019 sia nel 2021-2023 passa da 25 a 36 recensioni negative su 100. Il totale passa da 31 a 74.
- **Succedeva già prima.** Tra il 2016-2017 e il 2018-2019 il totale sale da 21 a 31, mentre chi ha scritto in entrambi i periodi resta fermo a 16.
- **Non sono solo i rimborsi.** Senza le recensioni in inglese che parlano di rimborsi, cancellazioni o Covid, le negative salgono comunque da 31 su 100 nel 2019 a 68 nel 2022.

![Tra il 2018-2019 e il 2021-2023 le recensioni negative passano da 31 a 74 su 100, ma da 25 a 36 tra le stesse persone](docs/immagini/stesse_persone.jpg)

### Il risultato regge?

Recensioni negative ogni 100, cambiando il modo di contare:

| Prova | 2019 | 2022 |
|---|---:|---:|
| Tutte le recensioni | 35,1 | 73,4 |
| Ogni persona conta una volta l'anno | 37,0 | 74,7 |
| Solo compagnie presenti in entrambi gli anni | 33,5 | 73,6 |
| Solo recensioni non in inglese | 33,3 | 71,2 |
| Le compagnie escluse, nelle lingue raccolte per intero | 23,4 | 75,0 |

Estraendo a caso le persone mille volte, la quota resta quasi sempre tra 34,7 e 35,4 nel 2019 e tra 72,8 e 74,0 nel 2022 (intervalli al 95%). Per le stesse persone, l'aumento di 11,3 punti ha un margine di 2,2.

## Scelte sui dati

- **Copie.** Le righe raccolte erano 4.364.285, ma le recensioni diverse sono 1.399.800. Ognuna conta una volta sola.
- **Solo compagnie complete.** Le recensioni delle compagnie più grandi erano state raccolte filtrando per stelle e per rotta, e alcune parti mancano. Per alcune il voto medio risultava sbagliato di oltre una stella. L'inchiesta usa le 533 compagnie, su 621, per cui c'è almeno il 95% delle recensioni dichiarate da TripAdvisor.
- **Periodo.** Conta l'anno del viaggio, dal 2016 al 2023. Restano fuori le recensioni senza data del viaggio.
- **Lo stesso tempo per scrivere.** Un viaggio del 2019 ha avuto anni per essere raccontato, uno del 2023 pochi mesi. Per il confronto con il 2023 contano solo i viaggi di gennaio-aprile recensiti entro maggio dello stesso anno.
- **Stesse persone.** Sono riconosciute dal nome del profilo. Ognuna conta uno, anche se ha scritto molte recensioni.
- **Rimborsi.** Le recensioni sul tema sono trovate con un [elenco di parole](config/rimborsi.csv), solo in inglese.
- **La cabina.** Ogni posto vale un centesimo delle recensioni del 2019. Quali posti restino occupati è una scelta grafica: contano solo i totali.

## Come funziona

| File | Cosa fa |
|---|---|
| [dati.py](airlines/dati.py) | Legge il database SQLite e tiene le compagnie complete |
| [analisi.py](airlines/analisi.py) | Riduce le recensioni ai totali in [risultati/airlines.json](risultati/airlines.json) |
| [testi.py](airlines/testi.py) | Scrive le frasi con i numeri calcolati e si ferma se una conclusione non è più vera |
| [pagina.py](airlines/pagina.py) | Disegna la pagina dai totali e dai file in [web](web) |

La pagina pubblicata si rigenera dai totali, senza le recensioni:

```
python -m airlines.pagina
```

## Provare il codice con dati inventati

I totali non si possono ricalcolare, perché le recensioni reali non sono incluse. Si può però vedere tutto il codice in funzione con compagnie, utenti e recensioni **inventati**. Serve Python 3.11 o successivo:

```
pip install -r requirements.txt
python esempio/genera_dati.py
python -m airlines.pagina --esempio
python -m pytest
```

Il risultato è in `esempio/dati/index.html`. La pagina pubblicata non cambia.

## Dati, diritti e privacy

- Le recensioni sono state raccolte da TripAdvisor tra maggio e luglio 2023. I termini del sito non permettono di raccoglierle in automatico né di ridistribuirle senza autorizzazione, quindi **qui non ci sono** né i dati né gli script di raccolta.
- Dei dati reali restano solo i totali. Non ci sono testi, utenti o nomi di compagnie, e ogni percentuale si basa su almeno 50 recensioni.
- Il progetto non ha alcun legame con TripAdvisor né con le compagnie aeree.

## Limiti

- Una recensione non è un passeggero: chi recensisce non rappresenta tutti i viaggiatori.
- Il calo delle recensioni può dipendere anche da come si usa TripAdvisor. Non spiega però perché le positive calino molto più delle negative.
- Chi ha scritto sia prima sia dopo la pandemia è un gruppo piccolo e più abituato della media a recensire. È un indizio forte, non una prova definitiva.
- Il traffico IATA riguarda tutto il mondo e tutto il 2023, non le 533 compagnie né i soli mesi confrontati.
- Le compagnie più grandi non ci sono. Le loro recensioni nelle lingue raccolte per intero danno però lo stesso risultato.
- I rimborsi sono riconosciuti da un elenco di parole, quindi con qualche errore: «credit card», per esempio, conta come un rimborso.

## Licenza

Il codice è distribuito con [licenza MIT](LICENSE). La licenza non riguarda i dati di TripAdvisor.
