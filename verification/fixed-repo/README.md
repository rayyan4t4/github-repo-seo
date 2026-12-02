# Weak Repo — Sales Data Cleaner for Small Shops

## Problem

Small shop owners keep their sales records in messy spreadsheets and notebooks.
Totals are wrong, duplicate rows hide real revenue, and nobody can tell which
products actually sell.

## Solution

This tool cleans a raw sales CSV with pandas and scikit-learn: it removes
duplicates, fixes inconsistent product names, flags outlier rows, and produces
a tidy monthly summary that a non-technical owner can read at a glance.

## Quick start

```bash
pip install -r requirements.txt
python clean_sales.py sales.csv
```

Open `analysis.ipynb` to explore the cleaned data interactively.

## License

MIT — see [LICENSE](LICENSE).
