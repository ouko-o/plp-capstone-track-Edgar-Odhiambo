# Data documentation

## Source and access

- **Dataset:** Online Retail, donated by Daqing Chen.
- **Source:** UCI Machine Learning Repository, dataset 352, https://archive.ics.uci.edu/dataset/352/online+retail
- **Citation:** Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33.
- **License:** Creative Commons Attribution 4.0 International (CC BY 4.0), as stated on the UCI dataset page. Attribute the source in any redistributed derivative.
- **Accessed:** 2026-12-12.
- **Size / retrieval:** 22.6 MB ZIP containing `Online Retail.xlsx`. `src/data_loader.py` downloads and extracts it on first run. The downloaded raw workbook is not committed.
- **Grain:** one transaction line (invoice × product line); not one customer or one order.
- **Period:** 1 December 2010 through 9 December 2011 (source date format is day/month/year; inspect parsed values in the notebook).

## Fields used

`InvoiceNo` (invoice identifier; values beginning with `C` indicate cancellation), `StockCode` (product code), `Description` (product label), `Quantity`, `InvoiceDate`, `UnitPrice` (GBP), and `Country`. `CustomerID` exists in the source but is not included in the clean analytical table or published outputs.

## Table grains

- **Raw source:** one row per transaction line (`InvoiceNo` × `StockCode`, with quantity and unit price).
- **`clean_transactions.csv` / `line_items`:** one cleaned source transaction line, without `CustomerID`. The CSV and SQLite fact table have the same grain.
- **`products`:** one row per retained `StockCode`, with its preferred description.
- **Shareable Tableau extract:** one row per country-month segment that has at least 20 distinct invoices.

The cleaning pipeline standardizes text and types, removes exact duplicate source rows and rows missing essential transaction fields, rejects non-numeric or zero quantities and negative unit prices, and parses invoice dates. Negative quantities and cancellation invoices are retained and flagged so they can be analyzed rather than mistaken for ordinary sales.

## Ethics and Privacy Statement

The source has no names, email addresses, or street addresses. `CustomerID` is a persistent customer-level identifier and is treated as personal/pseudonymous data even though it is numeric. It is not needed for this project's business questions: it is excluded from all clean tables, SQLite tables, charts, dashboard extracts, and Excel exports. Invoice numbers and exact transaction timestamps can also enable linkage to individual activity; published outputs use aggregated month/country/product summaries and do not display invoice-level records. Country and product breakdowns describe groups, not people. Small groups should be suppressed before any public dashboard is published (the analysis export excludes country-month groups with fewer than 20 distinct invoices). No attempt is made to re-identify customers.

The raw workbook is downloaded locally and is Git-ignored. Do not upload row-level data or customer identifiers to Tableau Public or another public service. The source's public availability does not remove the responsibility to minimize disclosure.

## Regeneration

From the repository root, run `01_cleaning.ipynb`. It calls the included `src/data_loader.py` and writes the cleaned CSV and SQLite database under `data/processed/`. The source is below 50 MB; no manual download is needed.
