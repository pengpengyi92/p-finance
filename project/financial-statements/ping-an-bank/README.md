# Ping An Bank — Ten-year Financial Statement Database (FY2016–FY2025)

**Timestamp:** 2026-12-18T02:15:43+08:00  
**Issuer:** Ping An Bank Co., Ltd. (000001.SZ) · Chinese Accounting Standards for Business Enterprises (CAS/ASBE) · fiscal year ends December 31

A sibling project to [Tencent](../tencent/) in P-Finance's public financial statement research collection. A bank-specific accounting dataset — not the financial data of Ping An Insurance Group. 

## Research question and measured result

Can an issuer’s ten years of three annual principal statements be converted into a reproducible, source-linked database without erasing bank-specific accounting and comparison-period changes?

**1,238 line-item observations over ten fiscal years.** All 307 exact reconciliation checks pass. A regression test rebuilds the database twice, compares all mapped facts with the committed snapshot, verifies selected reported figures and cross-checks every Python Margin factor against SQL. This is a descriptive data foundation; no alpha or return prediction has been tested.

| Data | Observations | File |
|---|---:|---|
| Income statement (including comprehensive income and EPS) | 374 | [CSV](data/income_statement.csv) |
| Balance sheet | 442 | [CSV](data/balance_sheet.csv) |
| Cash flow statement | 422 | [CSV](data/cash_flow_statement.csv) |
| Public SQLite snapshot | 1,238 | [Database](data/ping_an_bank.sqlite) |

- [SQLAlchemy models](models.py), [rebuild script](build_database.py), [SQL DDL and metrics view](schema.sql), [validator](validate.py), [regression tests](test_database.py).
- [Source ledger](SOURCES.md) and [source manifest with PDF SHA-256 and page numbers](source_manifest.csv).
- [Margin factor class](margin.py), [metrics.sql](metrics.sql), [annual derived factors](analysis/annual_metrics.csv), [research card](analysis/README.md).

## Rebuild

From this project folder (Python 3.11+, SQLAlchemy 2.x):

```sh
python -m pip install -r requirements.txt
python build_database.py
python validate.py
python export_analysis.py
python -m unittest -v test_database
```

Generated DB is an isolated issuer-specific research snapshot, not Deep Funding's database. It contains only public facts. The original CSVs are the canonical inputs; the builder validates then atomically replaces its output.

## Query examples

```sql
SELECT fiscal_year, revenue, net_interest_income, operating_profit,
       net_profit, cost_to_income_ratio, net_profit_margin,
       impairment_to_revenue_ratio
FROM annual_financial_metrics
ORDER BY fiscal_year;
```

```python
from sqlalchemy import create_engine, select, text
from sqlalchemy.orm import Session
from models import BalanceSheet
from margin import Margin

engine = create_engine("sqlite:///data/ping_an_bank.sqlite")
with Session(engine) as session:
    q = select(BalanceSheet).where(
        BalanceSheet.section == "assets",
        BalanceSheet.line_item == "loans_and_advances_to_customers",
    ).order_by(BalanceSheet.fiscal_year)
    for fact in session.scalars(q):
        print(fact.fiscal_year, fact.value, fact.unit, fact.source_url)

with engine.connect() as conn:
    row = conn.execute(text(
        "SELECT * FROM annual_financial_metrics WHERE fiscal_year=2025"
    )).mappings().one()
    print(Margin(row).calculate())
```

## Data boundary

- All monetary statement amounts are CNY million, EPS is CNY/share. Outflows and expenses are negative; explicit report dashes are zero; missing undisclosed facts have no row.
- 2016–2019 issuer bank-only; 2020–2025 consolidated group. Five paired annual vintages; some prior-year comparisons were re-presented, and 2020 credit-card installment income was reclassified. The source_kind records the entity scope. Seven PDF documents supply exact page-linked facts; PDF files are not redistributed.
- Income statement includes main comprehensive-income rows and a directly disclosed attributable-profit fact from financial-statement note. Balance sheet equity details are nested, not additive to total equity. Cash flow includes principal direct-method statement, not separate supplementary indirect reconciliation.
- Bank accounting line items and cash equivalents are not interchangeable with generic industrial-company definitions. No fake gross margin or NIM. The SQL view deliberately masks the first year and 2020 scope transition for YoY growth or two-point average returns.
- No quarter-level observations, trading prices, point-in-time filing-version availability dataset, forecast, or investment recommendation. See SOURCES and analysis for limitations.
