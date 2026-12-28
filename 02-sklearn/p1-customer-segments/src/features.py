"""Una riga per cliente, calcolata con le sole transazioni precedenti a `as_of`."""

import pandas as pd

FEATURES = ["recency_days", "frequency", "monetary", "tenure_days",
            "avg_order", "distinct_products", "return_rate", "active_months"]
RFM = ["recency_days", "frequency", "monetary"]


def build_customer_features(transactions: pd.DataFrame, as_of) -> pd.DataFrame:
    """`transactions` è l'uscita di `clean_transactions`. Nessuna informazione dal giorno `as_of` in poi."""
    as_of = pd.Timestamp(as_of)
    past = transactions[transactions["InvoiceDate"] < as_of]
    bought = past[~past["is_return"]].assign(month=lambda d: d["InvoiceDate"].dt.to_period("M"))
    by_customer = bought.groupby("customer_id")

    out = pd.DataFrame({
        "recency_days": (as_of - by_customer["InvoiceDate"].max()).dt.days,
        "frequency": by_customer["Invoice"].nunique(),
        "tenure_days": (as_of - by_customer["InvoiceDate"].min()).dt.days,
        "distinct_products": by_customer["StockCode"].nunique(),
        "active_months": by_customer["month"].nunique(),
    })
    gross = by_customer["amount"].sum()
    returned = -past[past["is_return"]].groupby("customer_id")["amount"].sum()
    returned = returned.reindex(out.index, fill_value=0.0)

    # Un reso può riferirsi ad acquisti precedenti all'inizio dei dati: la spesa netta non scende sotto zero
    out["monetary"] = (gross - returned).clip(lower=0)
    out["avg_order"] = gross / out["frequency"]
    out["return_rate"] = (returned / gross).clip(upper=1)
    return out[FEATURES]
