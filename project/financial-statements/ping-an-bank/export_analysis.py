"""Export all rows of the SQL metrics view as the derived CSV."""
import csv
from pathlib import Path
import sqlite3

ROOT=Path(__file__).resolve().parent
with sqlite3.connect(ROOT/"data"/"ping_an_bank.sqlite") as conn:
    cursor=conn.execute("SELECT * FROM annual_financial_metrics ORDER BY ticker, fiscal_year")
    destination=ROOT/"analysis"/"annual_metrics.csv"
    with destination.open("w",encoding="utf-8",newline="") as f:
        writer=csv.writer(f)
        writer.writerow([col[0] for col in cursor.description])
        writer.writerows(cursor)
