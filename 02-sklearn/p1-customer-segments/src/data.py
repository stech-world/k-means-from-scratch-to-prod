"""Caricamento e pulizia delle transazioni di Online Retail II (UCI id 502)."""

import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

RAW_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"
URL = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"
ZIP_PATH = RAW_DIR / "online_retail_II.zip"
XLSX_PATH = RAW_DIR / "online_retail_II.xlsx"
PARQUET_PATH = RAW_DIR / "transactions.parquet"

# Codici che non sono prodotti: spedizioni, commissioni, sconti, aggiustamenti, prove
NOT_PRODUCTS = r"^(?:POST|DOT|C2|C3|M|m|D|S|B|CRUK|PADS|AMAZONFEE|BANK CHARGES|ADJUST2?|TEST\d+|GIFT|gift_.*)$"


def load_transactions() -> pd.DataFrame:
    """Le righe di fattura così come sono. Al primo avvio scarica lo zip, legge l'Excel (minuti) e salva il Parquet."""
    if not PARQUET_PATH.exists():
        RAW_DIR.mkdir(parents=True, exist_ok=True)
        if not XLSX_PATH.exists():
            if not ZIP_PATH.exists():
                urllib.request.urlretrieve(URL, ZIP_PATH)
            with zipfile.ZipFile(ZIP_PATH) as archive:
                archive.extract(XLSX_PATH.name, RAW_DIR)
        sheets = pd.read_excel(XLSX_PATH, sheet_name=None, dtype={"Invoice": str, "StockCode": str, "Description": str})
        df = pd.concat([sheet.assign(sheet=name) for name, sheet in sheets.items()], ignore_index=True)
        df.to_parquet(PARQUET_PATH, index=False)
    return pd.read_parquet(PARQUET_PATH)


def drop_sheet_overlap(df: pd.DataFrame) -> pd.DataFrame:
    """I due fogli si sovrappongono all'inizio di dicembre 2010: di quelle fatture si tiene la copia del secondo."""
    first, second = sorted(df["sheet"].unique())
    repeated = set(df.loc[df["sheet"] == second, "Invoice"])
    return df[(df["sheet"] == second) | ~df["Invoice"].isin(repeated)].drop(columns="sheet")


def clean_transactions(df: pd.DataFrame) -> pd.DataFrame:
    """Righe attribuibili a un cliente, solo prodotti veri con un prezzo. I resi restano, con quantità negativa."""
    df = drop_sheet_overlap(df).drop_duplicates()
    df = df.dropna(subset=["Customer ID"])
    df = df[~df["StockCode"].str.match(NOT_PRODUCTS)]
    df = df[df["Price"] > 0]
    df = df.assign(
        customer_id=df["Customer ID"].astype("int64").astype(str),
        amount=df["Quantity"] * df["Price"],
        is_return=df["Invoice"].str.startswith("C"),
    )
    return df.drop(columns="Customer ID").reset_index(drop=True)
