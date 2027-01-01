import re
import pandas as pd
from pathlib import Path

RAW_CSV = Path("data/raw_data.csv")
PROCESSED_CSV = Path("data/processed_data.csv")


def clean_price(raw_price) -> float:
    """Membersihkan string harga (misal: 'Rp 1.250.000,-' atau '£51.77') menjadi float."""
    if isinstance(raw_price, (int, float)):
        return float(raw_price)
    text = str(raw_price).strip()
    text = re.sub(r"[^0-9.,]", "", text)
    if not text:
        return 0.0
    if text.count(".") > 1 or ("," in text and text.rfind(",") > text.rfind(".")):
        text = text.replace(".", "").replace(",", ".")
    elif "." in text and len(text.split(".")[-1]) == 3:
        text = text.replace(".", "")
    else:
        text = text.replace(",", "")
    try:
        return float(text)
    except ValueError:
        return 0.0


def save_and_clean(items: list[dict]) -> list[dict]:
    """Menyimpan data mentah ke CSV, membersihkan format harga, lalu simpan ke processed_data.csv."""
    if not items:
        return []

    RAW_CSV.parent.mkdir(parents=True, exist_ok=True)
    df_raw = pd.DataFrame(items)
    df_raw.to_csv(RAW_CSV, index=False)

    df = df_raw.copy()
    if "name" not in df.columns:
        return []

    if "raw_price" in df.columns:
        df["price"] = df["raw_price"].apply(clean_price)
    elif "price" in df.columns:
        df["price"] = df["price"].apply(clean_price)
    else:
        df["price"] = 0.0

    df["name"] = df["name"].astype(str).str.strip()
    if "category" in df.columns:
        df["category"] = df["category"].fillna("Umum").astype(str).str.strip()
    else:
        df["category"] = "Umum"

    df = df[df["price"] > 0].drop_duplicates(subset=["name", "price"])
    df.to_csv(PROCESSED_CSV, index=False)
    return df.to_dict(orient="records")