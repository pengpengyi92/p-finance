# Tencent — Ten-year Financial Statement Database (FY2016–FY2025)

**Timestamp:** 2026-12-18T02:06:56+08:00  
**Company:** Tencent Holdings Limited (0700.HK) · consolidated IFRS · fiscal year ends December 31

## Research question

Can ten years of disclosed statement-line data be represented in a single auditable
local database and reconciled before using it for fundamental or quantitative research?

**Result:** 1,208 factual line-item observations over ten fiscal years; 229 exact
reconciliation checks passed, including cash continuity between adjacent years.
The database contains the three principal consolidated statements, not the separate
statement of comprehensive income, changes in equity, footnotes, or quarterly reports.
2026 is excluded because the annual fiscal period is not complete.

## Files

- [Income statement](data/income_statement.csv) (212 observations)
- [Balance sheet](data/balance_sheet.csv) (532 observations)
- [Cash flow statement](data/cash_flow_statement.csv) (464 observations)
- [SQLite database](data/tencent.sqlite) — generated public-only snapshot
- [SQL schema](schema.sql), [SQLAlchemy models](models.py), [build script](build_database.py), [validation](validate.py)
- [SQL metrics view](metrics.sql), [analysis](analysis/README.md), [derived annual metrics CSV](analysis/annual_metrics.csv)

The canonical source is the three CSVs. Each row has ticker, fiscal year, section,
normalized line-item identifier, signed value, unit, report year, presentation,
source kind and direct PDF page URL. CSV values are in millions of CNY except EPS,
which is CNY per share. A printed dash is stored as zero; a line not separately
reported in the source is absent, never imputed as zero. Group-specific keys distinguish
current/non-current line items. Amounts are negative for costs or cash outflows.
A factual numerical transcription and original analysis are supplied; annual report
PDFs and copyrighted narrative are not redistributed. Tencent owns its filings;
public disclosure does not imply that the documents are licensed under this repository's MIT license.
See [sources and scope](SOURCES.md).

## Rebuild and query

Run from this folder (Python 3.11+, SQLAlchemy 2.x):

```sh
python -m pip install -r requirements.txt
python build_database.py
python validate.py
python export_analysis.py
python -m unittest -v test_database
```

The generated database is distinct from the private Deep Funding database.
The importer validates then atomically replaces the generated output. For private
analysis, use a separate local copy and never commit private inputs.

Example SQL:

```sql
SELECT fiscal_year, revenue, gross_margin, parent_net_profit, cfo
FROM annual_financial_metrics
WHERE ticker = '0700.HK'
ORDER BY fiscal_year;
```

```python
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from models import IncomeStatement

engine = create_engine("sqlite:///data/tencent.sqlite")
with Session(engine) as session:
    q = select(IncomeStatement).where(
        IncomeStatement.ticker == "0700.HK",
        IncomeStatement.line_item == "revenue",
    ).order_by(IncomeStatement.fiscal_year)
    for r in session.scalars(q):
        print(r.fiscal_year, r.value, r.unit, r.source_url)
```

## Method and limits

Five report vintages cover two fiscal periods each (FY2017/2016, 2019/2018,
2021/2020, 2023/2022, 2025/2024). Some balance-sheet pages use the corresponding
audited annual-results announcement; some 2023 lines use a later official reprint.
This is a historical research snapshot, not a point-in-time (PIT) dataset.
The 2018 cash flow and revenue segment presentation and the 2022 income statement
presentation are comparative/restated; reported operating-profit definitions
change across the 2021/2022 boundary. See sources. For backtests, obtain the original
publication dates, contemporaneous original filings, and versioned restatements;
do not pretend comparative data was known during the fiscal year. The metrics view
assumes exactly one chosen observation per company/year/section/line; validate rejects
ambiguous vintages. The composite primary key includes report year for future extensions.

No investment recommendation, price data, alpha validation or prediction is provided.
Mechanical checks verify internal arithmetic; they do not establish independent audit
or eliminate OCR/transcription error. A human can audit each datum against its page URL.
