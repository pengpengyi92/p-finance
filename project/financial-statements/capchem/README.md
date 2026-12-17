# Capchem (新宙邦) — FY2016–FY2025 financial statements

**Ticker:** 300037.SZ · **Scope:** consolidated audited CAS/ASBE principal statements · **Currency:** CNY.

The three canonical CSVs contain 1,220 reported numeric observations: balance sheet
532, income statement 344, cash flow statement 344. Each row includes fiscal year,
report vintage, accounting presentation, unit, original extracted label and source
PDF page. No blank values are fabricated; explicit dashes are represented as zero.
Some wrapped Chinese source labels are extracted prefixes, with the full label
available on the linked page. Amounts use CNY yuan, EPS uses CNY/share.
The 2017 report reports asset impairment as a positive deduction; later reports
show signed losses. No artificial R&D series is filled in for 2016–2017.

## Reproduce and query

Run from this directory:

```bash
python -m pip install -r requirements.txt
python build_database.py
python export_analysis.py
python -m unittest -v test_database.py
```

The included SQLite file is `data/capchem.sqlite`. SQL can be used directly:

```sql
SELECT * FROM income_statement WHERE fiscal_year = 2025;
SELECT * FROM balance_sheet WHERE fiscal_year = 2025;
SELECT * FROM cash_flow_statement WHERE fiscal_year = 2025;
SELECT * FROM annual_financial_metrics ORDER BY fiscal_year;
```

Or use SQLAlchemy 2.x ORM in Python:

```python
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from models import IncomeStatement, BalanceSheet, CashFlowStatement
from margin import Margin

engine = create_engine("sqlite:///data/capchem.sqlite")
with Session(engine) as session:
    rows = session.scalars(
        select(IncomeStatement).where(IncomeStatement.fiscal_year == 2025)
    ).all()
    print([(r.line_item, r.value) for r in rows])
    print(Margin(session).annual(2025))
```

`margin.py` provides 11 ratios and two derived monetary values;
`analysis/annual_factors.csv` exports the results. `metrics.sql` offers the
equivalent SQL view, and `analysis/annual_metrics.csv` includes base inputs.
Gross profit = revenue − cost of revenue. Simple FCF = operating cash flow −
cash paid to acquire/build long-term assets (not unlevered FCF). Ratios are
fractions, not percentages. Incomplete fields yield null rather than zero.
These are descriptive financial factors, not investment recommendations or
a point-in-time backtest.

## Validation

All 10 years pass 276 exact cent-level reconciliation checks (asset, liability,
equity and cash-flow subtotals, profit bridge, cash balance bridge, etc.).
The round-trip test compares all 1,220 CSV observations with the rebuilt SQLite
database and verifies SQL and ORM factor agreement.

## Sources and limitations

See [SOURCES.md](SOURCES.md) and [source_manifest.csv](source_manifest.csv).
Each odd-year audited filing supplies its current and previous comparative year.
This preserves the disclosed comparative presentation, not necessarily the
original publication-year vintage. Do not use the comparative series for an
as-of backtest without reconstructing original releases and release dates.
Only the three primary consolidated statements are included, not notes,
parent-only statements, equity-change statements, or quarterly reports.
