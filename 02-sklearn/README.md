# 02 – K-means con scikit-learn

Da qui in poi si usa `sklearn` (la sezione 01 era solo didattica). La sezione comprende **tre cose**: esplorazione dei dati, scelta degli iperparametri e implementazione con scikit-learn.

## Requisiti comuni

**Dati**
- Il dataset **non** si scarica con `ucimlrepo` (l'id `502` non è disponibile per l'import): `src/data.py` scarica lo zip da `https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip` (circa 45 MB), legge i due fogli Excel e salva una copia in Parquet in `data/raw/`.
- `data/raw/` è in `.gitignore`: i dati non vanno versionati.

**Codice**
- Caricamento e pulizia delle transazioni in `src/data.py`.
- Feature per cliente in `src/features.py`: `build_customer_features(transactions, as_of)` usa **solo** le transazioni precedenti ad `as_of`.
- Trasformazioni, scaling e k-means in un'unica `Pipeline` in `src/pipeline.py`.
- Metriche e stabilità in `src/evaluation.py`.
- Il codice in `src/` deve girare anche con **scikit-learn 1.4** (versione del container SageMaker): evitare API introdotte dopo.

**Notebook**
- `01_eda.ipynb`: qualità delle transazioni, decisioni di pulizia motivate, feature per cliente, correlazioni.
- `02_clustering.ipynb`: feature, logaritmo, scaler e k, scelti con silhouette, Davies–Bouldin, Calinski–Harabasz, dimensione dei gruppi e stabilità su campioni bootstrap; profilo dei gruppi; assegnazione di un cliente nuovo.

**Output**
- `artifacts/segmenter.joblib`: la pipeline completa (non versionata).
- `artifacts/metrics.json`: `as_of`, feature, k, metriche, dimensione dei gruppi, versione di scikit-learn.

## Problemi

| Cartella | Problema |
|---|---|
| [`p1-customer-segments`](p1-customer-segments/) | Segmentazione dei clienti di un e-commerce |
