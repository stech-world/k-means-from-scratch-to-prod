# K-means

Quarto algoritmo della raccolta, dopo [`tree-ensembles`](../tree-ensembles/). È il primo **senza target**: non c'è una risposta giusta da prevedere, si cerca una **struttura** nei dati. Lo strumento è il **clustering** (raggruppare esempi simili), qui con k-means.

## Perché il non supervisionato dopo i modelli supervisionati

- Fino a qui la qualità di un modello si misurava confrontando le previsioni con il target. Senza etichette bisogna cambiare domanda: i gruppi sono **compatti e separati**? Sono **stabili** se cambio campione o seed? Sono **utili** per il business? Imparare a valutare senza etichette è una competenza a sé.
- Le **distanze** diventano il cuore del modello: scaling, trasformazioni (log) e scelta delle feature decidono il risultato molto più che negli alberi.
- Concetti nuovi:
  - distanza euclidea e perché lo **scaling** cambia i cluster;
  - **k-means**: algoritmo di Lloyd, inizializzazione **k-means++**, inerzia, minimi locali e inizializzazioni multiple;
  - **scelta di k**: metodo del gomito, silhouette, indici di Davies–Bouldin e Calinski–Harabasz, e giudizio di business;
  - **limiti di k-means** (cluster sferici di dimensione simile, sensibilità agli outlier).

## Struttura

```
k-means/
├── 01-from-scratch/            # k-means in NumPy + approfondimenti matematici + esercizio sulle cifre
├── 02-sklearn/
│   └── p1-customer-segments/   # studio in notebook del problema (sezione 02)
└── 03-production/
    └── p1-customer-segments/   # segmento del cliente in tempo reale per il CRM, con Feature Store e multi-model endpoint
```

## Il problema

| | P1 – Segmentazione clienti di un e-commerce |
|---|---|
| Dataset | [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii) (UCI id `502`, e-commerce britannico di articoli da regalo, dicembre 2009 – dicembre 2011) |
| Righe | circa 1,07 milioni di righe di fattura (un prodotto per riga), qualche migliaio di clienti identificati |
| Feature | 8 colonne di transazione (fattura, prodotto, descrizione, quantità, data, prezzo, cliente, paese): le **feature per cliente** si costruiscono da zero |
| Target | **nessuno** |
| Caso d'uso | il CRM chiede il **segmento** di un cliente per scegliere comunicazioni e offerte; il marketing vuole sapere come si spostano i clienti tra segmenti mese per mese |
| Produzione | **API real-time** che legge le feature da **SageMaker Feature Store** e interroga un **multi-model endpoint** (un modello per mercato e versione); ricalcolo mensile e monitoraggio degli spostamenti tra segmenti |

**Perché questo dataset**: dati transazionali grezzi e "sporchi" (resi, annulli, clienti senza ID, prodotti che non sono prodotti), da trasformare in una tabella per cliente. È il lavoro tipico di una segmentazione reale, e obbliga a ragionare su **a quale data** sono calcolate le feature: un tema che in produzione diventa il Feature Store.

## Ordine consigliato

1. `01-from-scratch` → k-means implementato a mano, provato sulle immagini delle cifre.
2. `02-sklearn/p1-customer-segments` → pulizia delle transazioni, feature per cliente, scelta degli iperparametri, k-means con scikit-learn.
3. `03-production/p1-customer-segments` → feature in un Feature Store, modelli su un multi-model endpoint.

## Ambiente

```bash
uv sync        # crea .venv con le dipendenze di pyproject.toml
uv run jupyter lab
```

Librerie nuove rispetto agli algoritmi precedenti: `openpyxl` (lettura del file Excel del dataset).
