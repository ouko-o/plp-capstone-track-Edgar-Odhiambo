"""Download and load the UCI Online Retail source workbook."""

from __future__ import annotations

from pathlib import Path
from urllib.request import urlretrieve
from zipfile import ZipFile

import pandas as pd


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = REPOSITORY_ROOT / "data" / "raw"
ZIP_PATH = RAW_DIR / "online-retail.zip"
WORKBOOK_PATH = RAW_DIR / "Online Retail.xlsx"
DATASET_URL = "https://archive.ics.uci.edu/static/public/352/online+retail.zip"


def ensure_workbook() -> Path:
    """Download and safely extract the source workbook if it is not present."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    if WORKBOOK_PATH.exists():
        return WORKBOOK_PATH
    if not ZIP_PATH.exists():
        print(f"Downloading UCI Online Retail dataset: {DATASET_URL}")
        urlretrieve(DATASET_URL, ZIP_PATH)
    with ZipFile(ZIP_PATH) as archive:
        members = [name for name in archive.namelist() if Path(name).name.lower() == "online retail.xlsx"]
        if not members:
            raise FileNotFoundError("The UCI archive did not contain Online Retail.xlsx.")
        with archive.open(members[0]) as source, WORKBOOK_PATH.open("wb") as target:
            target.write(source.read())
    return WORKBOOK_PATH


def load_raw_transactions() -> pd.DataFrame:
    """Load the source workbook's transaction sheet as a pandas DataFrame."""
    path = ensure_workbook()
    return pd.read_excel(path, engine="openpyxl")
