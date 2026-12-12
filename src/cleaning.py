"""Reusable cleaning for the UCI Online Retail transaction-line dataset."""

from __future__ import annotations

import pandas as pd


EXPECTED_COLUMNS = (
    "InvoiceNo",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "UnitPrice",
    "CustomerID",
    "Country",
)


def clean_transactions(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return a cleaned transaction-line frame and an auditable step log.

    Cancellation invoices and negative quantities are preserved and classified.
    CustomerID is deliberately excluded from the returned analytical data.
    """
    missing_columns = sorted(set(EXPECTED_COLUMNS) - set(raw.columns))
    if missing_columns:
        raise ValueError(f"Missing expected source columns: {missing_columns}")

    data = raw.loc[:, EXPECTED_COLUMNS].copy()
    initial_rows = len(data)
    log: list[dict[str, object]] = []

    def record(step: str, before: int, after: int, detail: str) -> None:
        log.append(
            {
                "step": step,
                "rows_before": before,
                "rows_after": after,
                "rows_removed": before - after,
                "detail": detail,
            }
        )

    data["InvoiceNo"] = data["InvoiceNo"].astype("string").str.strip()
    data["StockCode"] = data["StockCode"].astype("string").str.strip()
    data["Description"] = data["Description"].astype("string").str.strip()
    data["Country"] = data["Country"].astype("string").str.strip()

    before = len(data)
    data = data.drop_duplicates()
    record("remove_exact_duplicates", before, len(data), "Exact source-row duplicates removed.")

    before = len(data)
    essential = ["InvoiceNo", "StockCode", "InvoiceDate", "Country"]
    for column in essential:
        data[column] = data[column].replace("", pd.NA)
    data = data.dropna(subset=essential)
    record("remove_missing_essentials", before, len(data), "Rows missing invoice, product, date, or country removed.")

    before = len(data)
    data["Quantity"] = pd.to_numeric(data["Quantity"], errors="coerce")
    data["UnitPrice"] = pd.to_numeric(data["UnitPrice"], errors="coerce")
    data["InvoiceDate"] = pd.to_datetime(data["InvoiceDate"], errors="coerce", dayfirst=True)
    data = data.dropna(subset=["Quantity", "UnitPrice", "InvoiceDate"])
    record("parse_numeric_and_date", before, len(data), "Rows with unparseable quantity, price, or date removed.")

    before = len(data)
    data = data.loc[(data["Quantity"] != 0) & (data["UnitPrice"] >= 0)].copy()
    record("remove_invalid_values", before, len(data), "Zero quantities and negative unit prices removed; negative quantities retained as returns.")

    data["Description"] = data["Description"].fillna("Unknown").replace("", "Unknown")
    data["is_cancelled"] = data["InvoiceNo"].str.upper().str.startswith("C")
    data["is_return"] = (data["Quantity"] < 0) & ~data["is_cancelled"]
    data["line_revenue"] = data["Quantity"] * data["UnitPrice"]
    data["invoice_month"] = data["InvoiceDate"].dt.to_period("M").astype(str)

    clean = data.drop(columns=["CustomerID"]).reset_index(drop=True)
    record(
        "exclude_customer_identifier",
        len(data),
        len(clean),
        "CustomerID removed from the analytical output; row count unchanged.",
    )
    log.insert(
        0,
        {
            "step": "input",
            "rows_before": initial_rows,
            "rows_after": initial_rows,
            "rows_removed": 0,
            "detail": "Raw transaction-line rows received.",
        },
    )
    return clean, pd.DataFrame(log)
