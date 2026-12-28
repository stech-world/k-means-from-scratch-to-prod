# P1 – Segmentazione clienti di un e-commerce

Un e-commerce britannico di articoli da regalo tratta tutti i clienti allo stesso modo. Vuole dividerli in pochi **segmenti** con un nome e un'azione chiara. Non c'è un target.

| | |
|---|---|
| Dataset | [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii) (UCI `502`), dicembre 2009 – dicembre 2011 |
| Righe | 1.067.371 righe di fattura; dopo la pulizia 794.165, di 5.875 clienti |
| Data di riferimento | 1° luglio 2011: 5.016 clienti con almeno un acquisto |

## Notebook

1. [`01_eda.ipynb`](notebooks/01_eda.ipynb): fogli sovrapposti, clienti mancanti, resi, codici che non sono prodotti, feature per cliente.
2. [`02_clustering.ipynb`](notebooks/02_clustering.ipynb): scelta degli iperparametri, modello finale, profilo dei gruppi, salvataggio.

Codice condiviso in `src/`. Per eseguire, dalla cartella `k-means/`:

```bash
uv sync
uv run jupyter lab
```

## Risultati principali

Scelta: feature **RFM** (recency, frequency, monetary), `log1p`, `StandardScaler`, **k = 4**. Silhouette 0,37, ARI medio su 50 bootstrap 0,95.

| gruppo | clienti | quota della spesa |
|---|---|---|
| campioni | 14,5% | 65% |
| da risvegliare | 28,7% | 24% |
| recenti | 14,8% | 6% |
| persi | 42,0% | 6% |

- Le metriche interne preferiscono k = 2, che però al marketing dice poco.
- Senza logaritmo la silhouette sembra ottima (fino a 0,88) ma isola 2 o 3 clienti estremi.
- Resta fuori circa il 15% del fatturato, quello delle righe senza ID cliente.
