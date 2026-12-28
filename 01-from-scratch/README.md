# 01 – K-means from scratch

**Scopo esclusivamente didattico**: capire che cosa ottimizza k-means e perché può sbagliare. Solo NumPy (più matplotlib per i grafici); scikit-learn solo per caricare i dati e per i confronti.

## Riferimenti

Partire da [patrickloeber/MLfromscratch – kmeans.py](https://github.com/patrickloeber/MLfromscratch/blob/master/mlfromscratch/kmeans.py): stessa impostazione degli algoritmi precedenti (classe con `fit`/`predict`). Va esteso: il k-means di partenza ha solo l'inizializzazione casuale e cicli Python sulle distanze.

## Requisiti

| Notebook | Contenuto |
|---|---|
| [`01_kmeans.ipynb`](notebooks/01_kmeans.ipynb) | intuizione su 18 clienti, scaling, Lloyd, k-means++, classi `KMeans` e `Standardizer`, gomito e silhouette, controlli contro scikit-learn, dove k-means sbaglia |
| [`01_kmeans_approfondimenti.ipynb`](notebooks/01_kmeans_approfondimenti.ipynb) | dimostrazioni e perché, con celle autonome; si possono aggiungere sezioni in coda |
| [`02_cifre.ipynb`](notebooks/02_cifre.ipynb) | l'esercizio finale: k-means sulle cifre scritte a mano |

Niente `src/` né `tests/`: le celle riusabili iniziano con `# export`, come in tree-ensembles e knn.

### K-means
- Classe `KMeans(n_clusters=8, init="k-means++"|"random", n_init=10, max_iter=300, tol=1e-4, random_state=42)` con `fit(X)`, `predict(X)`, `fit_predict(X)`, `transform(X)` (distanze da ogni centroide) e gli attributi `cluster_centers_`, `labels_`, `inertia_`, `n_iter_`, `inertia_history_`.
- **Commenti estesi** su: la funzione obiettivo (inerzia = somma delle distanze al quadrato dal proprio centroide); i due passi di Lloyd (assegnazione, aggiornamento) e perché ciascuno non può far crescere l'inerzia; perché l'algoritmo converge ma solo a un **minimo locale**; come funziona **k-means++** e perché aiuta.
- Distanze **vettorizzate** (`‖x‖² − 2x·c + ‖c‖²` oppure broadcasting), senza cicli Python sulle righe.
- `n_init` inizializzazioni indipendenti, si tiene quella con l'inerzia più bassa.
- Gestione del **cluster vuoto** (un centroide che resta senza punti): decidere una strategia e documentarla.

### Metrica senza etichette
- Funzione `silhouette_score(X, labels)` implementata a mano (a: distanza media dal proprio cluster, b: distanza media dal cluster più vicino). Basta la versione O(n²) con la matrice delle distanze.

### Controlli di correttezza (al posto dei test)
Celle con `assert`:
- **K-means** su dati sintetici (`make_blobs`, 4 centri ben separati): ritrova i centri (tolleranza 0.1, dopo averli accoppiati con quelli veri) e adjusted Rand index = 1.
- **K-means** contro `sklearn.cluster.KMeans(n_init=10)` sulle cifre con k = 10: inerzia entro l'1%.
- `silhouette_score` uguale a quella di `sklearn.metrics` (tolleranza 1e-6).

### Dove k-means sbaglia (dati sintetici)
Tre grafici, ciascuno con il risultato di k-means e un commento:
- due "mezze lune" (`make_moons`): cluster non convessi;
- blob allungati (`make_blobs` trasformati con una matrice di deformazione) e blob di dimensioni molto diverse;
- due blob in cui una feature ha una scala 100 volte più grande dell'altra, **senza** e **con** standardizzazione.

### Esercizio
Dataset medio: **cifre scritte a mano** (`sklearn.datasets.load_digits`: 1.797 immagini 8×8 in scala di grigi, valori 0–16, 64 feature). Le etichette vere (0–9) **non** si usano mai per allenare: servono solo per verificare a posteriori.
1. Caricamento e visualizzazione di alcune cifre. Discutere se standardizzare i pixel (hanno già tutti la stessa scala; alcuni sono sempre 0).
2. **K-means con k = 10** sui pixel: centroidi visualizzati come immagini, inerzia, tempo di fit, adjusted Rand index e matrice di confusione rispetto alle etichette vere (dopo aver accoppiato ogni cluster con la cifra più frequente). Quali cifre finiscono nello stesso cluster?
3. **Scelta di k senza etichette**: inerzia (gomito) e silhouette per k da 2 a 20. Indicano 10? Commentare che cosa vuol dire per i problemi reali, dove il "k vero" non esiste.

## Criteri di completamento
- I notebook girano dall'inizio alla fine senza errori (gli `assert` passano).
- K-means sulle cifre (k = 10, `n_init=10`) in meno di 10 secondi.
- I grafici richiesti (casi in cui k-means sbaglia, centroidi delle cifre, gomito e silhouette) sono presenti e commentati.
- Ogni cella di codice è accompagnata da una breve spiegazione in markdown.

## Estensione facoltativa
**Gaussian Mixture Model** con l'algoritmo EM (covarianze diagonali): passo E (probabilità di appartenenza di ogni punto a ogni componente), passo M (medie, varianze e pesi aggiornati con quelle probabilità), log-verosimiglianza a ogni iterazione. Mostrare che k-means è il caso limite di un GMM con varianze uguali e assegnazioni "dure". Confronto con `sklearn.mixture.GaussianMixture(covariance_type="diag")` sulle mezze lune e sui blob allungati.

## Fuori scope
Clustering gerarchico, DBSCAN e mini-batch k-means.
