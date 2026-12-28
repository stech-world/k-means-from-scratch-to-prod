"""Metriche senza etichette: quanto i gruppi sono separati e quanto reggono a un cambio di campione."""

import numpy as np
from sklearn.base import clone
from sklearn.metrics import (adjusted_rand_score, calinski_harabasz_score,
                             davies_bouldin_score, silhouette_score)


def internal_metrics(model, X) -> dict:
    """Metriche calcolate nello spazio in cui lavora k-means (dopo trasformazioni e scaling)."""
    Z, labels = model[:-1].transform(X), model[-1].labels_
    return {
        "inerzia": model[-1].inertia_,
        "silhouette": silhouette_score(Z, labels),
        "davies_bouldin": davies_bouldin_score(Z, labels),
        "calinski_harabasz": calinski_harabasz_score(Z, labels),
        "gruppo più piccolo": int(np.bincount(labels).min()),
    }


def bootstrap_stability(model, X, n=50, seed=42) -> np.ndarray:
    """Riallena su n campioni con ripetizione e confronta (ARI) le assegnazioni di tutti i clienti."""
    reference = clone(model).fit(X).predict(X)
    rng = np.random.default_rng(seed)
    scores = []
    for _ in range(n):
        sample = X.iloc[rng.integers(0, len(X), len(X))]
        scores.append(adjusted_rand_score(reference, clone(model).fit(sample).predict(X)))
    return np.array(scores)
