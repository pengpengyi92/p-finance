# P Finance SQL | Fundamental-Driven Equity Research
**Status:** v0.2 research module · 2026-12-18 Asia/Shanghai

A small, source-linked financial research stack in the public P-Finance repository. Financial statements → SQL/SQLite storage and extraction → Python mathematical analysis → fundamental factors → charts and descriptive ranks. This is research tooling, not valuation, trading, alpha verification or an investment recommendation.

## Modules

| Module | Responsibility |
|---|---|
| [Database](Database/) | gzip-compressed CSVs of original, issuer-filing-derived numerical facts; source indexes, extraction scripts and validation; local generated SQLite database |
| [Python](Python/) | SQLAlchemy fact store, quarter normalization, `Margin` factor class, growth, time-series, cross-sectional and ranking, charts, tests |
| [SQL](SQL/) | Read-only reproducible queries: statement rows, margin inputs, coverage, revenue growth, source vintages |
| [Output](Output/) | Generated factor tables, ranks, coverage and SVG figures; compressed CSVs are normal CSV data with gzip transport |

The source window is 2016Q1–2025Q4: ten complete fiscal years, forty calendar-quarter ends per ticker. Research universe: Tencent Holdings (0700.HK), BYD (002594.SZ), Ping An Bank (000001.SZ), Meituan (3690.HK), and China Merchants Bank (600036.SH). Meituan has partial pre-IPO quarter coverage: the 2018 prospectus preserves FY2016/FY2017 audited financial facts, while comparative/interim disclosures supply some earlier periods. Exact missing observations are in the coverage audit. All amounts preserve reported currency and scale; the database normalizes monetary amounts to base currency. Explicitly separate consolidated net income and profit attributable to parent. No price, return or valuation data is included.

## Run
From the `SQL/` root, Python 3.11+:
```bash
python -m venv .venv
# Activate the venv for your OS.
python -m pip install -r Python/requirements.txt
export PYTHONPATH=Python
python -m unittest discover -s Python/tests -v
python -m pfinance.cli ingest --db Database/financial_statements.sqlite Database/filing_facts
python -m pfinance.cli analyze --db Database/financial_statements.sqlite --output Output \
    --plot gross_margin operating_margin net_margin operating_cash_flow_margin free_cash_flow_margin \
    bank_net_profit_to_net_revenue bank_net_interest_income_share bank_cost_income_ratio revenue_growth_yoy --svg \
    --rank-low capex_to_revenue cost_of_revenue_ratio selling_expense_ratio administrative_expense_ratio \
    rd_expense_ratio liabilities_to_assets bank_cost_income_ratio bank_credit_impairment_to_revenue
python -m pfinance.cli query --db Database/financial_statements.sqlite --sql SQL/02_margin_extract.sql --csv Output/margin_sql_extract.csv
python Database/coverage_audit.py Database/financial_statements.sqlite Output
```
PowerShell: replace the export statement with `$env:PYTHONPATH = "Python"`. A generated SQLite database is not committed; the checked-in facts rebuild it deterministically. The local generated tables include `financial_facts` (reported vintages) and `quarter_facts` (normalized latest quarter values). For historical analysis pass `--as-of YYYY-MM-DD` to analyze; unknown dates are excluded.

## Example Python
```python
from pfinance import FinancialDatabase, Margin
from pfinance.analysis import time_series, cross_section, rank_factors, revenue_growth
db = FinancialDatabase("Database/financial_statements.sqlite")
facts = db.quarters()
factors = Margin(facts).compute()
series = time_series(factors, "002594.SZ", "operating_margin")
peers = cross_section(factors, "2025-12-31", "operating_margin",
                      comparison_group="nonfinancial")
ranked = rank_factors(peers)
growth = revenue_growth(facts)
print(series.tail(), ranked[["ticker", "value", "rank", "eligible_count"]])
```

## Margins as fundamental factors

- Gross margin = gross profit / revenue, or (revenue − absolute cost of sales) / revenue.
- Operating, pre-tax, net and parent-net margins use their own income definitions / revenue.
- CFO, CFI, CFF and net change in cash each use signed reported cash flows / revenue. FCF proxy = (CFO − absolute cash capex) / revenue. These are diagnostically distinct factors, not interchangeable.
- Expense ratios include R&D, selling, administration, cost of revenue, tax and finance expense. Balance-sheet ratios include leverage, equity/assets, current ratio, and quarterly profit relative to ending assets or equity (not annualized ROA/ROE). EBITDA margin is only populated when compatible reported EBITDA is available.
- Banks' net revenue differs from industrial/technology revenue. Separate bank profit-to-revenue, interest-income share, fee-income share, cost-income and credit-impairment ratios. Net interest income/revenue is not NIM. Exclude conventional gross margin and FCF comparisons for banks.
- Revenue growth uses exact prior quarter or year-ago quarter. No forward fill. Missing or incompatible numerator/denominator, nonpositive denominators, or scope changes remain explicit unavailable fields.
- Cross-sectional rank is descriptive: specify direction; equal values receive average ranks; fewer than two eligible peers receive no rank. Nonfinancial group comparing BYD, Tencent and Meituan is not industry-neutral; bank-only group includes Ping An Bank and China Merchants Bank. Use industry group control as the universe grows. No factor predicts returns until a separate point-in-time, risk-controlled backtest is performed.

## Statement basis and provenance
Read [Database/README.md](Database/README.md) and [Output/README.md](Output/README.md). Use consolidated issuer reports wherever available; Ping An's pre-2020Q3 standalone-to-group scope change is noted. A-share income and cash flows are generally reported cumulative; compute Q2=H1−Q1, Q3=9M−H1, Q4=FY−9M, only if comparable input periods, units and scope match. Where an immediately preceding cumulative observation is missing, use the latest earlier YTD plus every intervening disclosed discrete quarter, or all prior reported quarters. Incomplete prior periods stay missing. Never difference balance-sheet stocks, EPS or non-additive ratios. Tencent income is typically already discrete; preserve direct quarter results and separately retain reported annual/YTD facts. Calendar quarter end is not the publication date. For historical factor research, use the actual filing availability date, especially later comparative filings; current normalized data is not a guarantee of complete historical vintage history.

**Data use:** the public module contains independently extracted numeric facts from linked issuer filings and original code/analysis, not full PDF reports, prose, commercial third-party scraped datasets or private data. No blanket rights clearance implied; review source terms before further redistribution. Source-extraction scripts are issuer-specific, optional and explicitly run; local downloaded PDFs/text caches are not included.

## Executed v0.2 snapshot
See [validation](Output/VALIDATION.md) for counts, test results, source limitations and exact period coverage. [Tencent disclosure methodology](Database/sources/tencent/SOURCE_NOTES.md), [BYD extraction checks](Database/sources/byd/byd_official_metadata.json), [Ping An Bank source notes](Database/sources/pingan/README.md), [Meituan source notes](Database/sources/meituan/README.md), [China Merchants Bank source notes](Database/sources/cmb/README.md).
