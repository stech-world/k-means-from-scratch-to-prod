"""Trasformazioni, scaling e k-means in un'unica Pipeline. Funzioni con un nome, così si salva con joblib."""

import numpy as np
from sklearn.cluster import KMeans
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, RobustScaler, StandardScaler

from .features import FEATURES

NOT_LOGGED = ["return_rate"]  # già tra 0 e 1
SEED = 42


def prepare(X, columns, log):
    """Sceglie le colonne e, se richiesto, applica log(1 + x) a quelle con code lunghe."""
    X = X[list(columns)].astype(float)
    if log:
        cols = [c for c in X.columns if c not in NOT_LOGGED]
        X[cols] = np.log1p(X[cols])
    return X


def make_segmenter(k: int, columns=FEATURES, log: bool = True, scaler: str = "standard", seed: int = SEED) -> Pipeline:
    """colonne e logaritmo -> scaling -> k-means."""
    return Pipeline([
        ("prepare", FunctionTransformer(prepare, kw_args={"columns": list(columns), "log": log})),
        ("scale", {"standard": StandardScaler, "robust": RobustScaler}[scaler]()),
        ("kmeans", KMeans(n_clusters=k, n_init=10, random_state=seed)),
    ])
