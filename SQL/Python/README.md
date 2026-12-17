# PFinance Python toolkit

SQLAlchemy + SQLite + pandas: growth, margins, financial ratios, time-series, cross-sectional comparisons, rankings and SVG/PNG figures.

From root, install dependencies (python -m pip install -r Python/requirements.txt), set PYTHONPATH=Python, then:

    python -m pfinance.cli ingest --db Database/financial_statements.sqlite Database/filing_facts/
    python -m pfinance.cli analyze --db Database/financial_statements.sqlite --output Output/ --svg --plot operating_margin net_margin operating_cash_flow_margin free_cash_flow_margin revenue_growth_yoy bank_net_profit_to_net_revenue bank_net_interest_income_share
    python -m pfinance.cli query --db Database/financial_statements.sqlite --sql SQL/02_margin_extract.sql --csv Output/sql_margin_extract.csv
    python -m unittest discover -s Python/tests -v

Ingest accepts explicit CSV/CSV.GZ files or directories containing only normalized fact files. Rebuild SQLite when replacing the complete evidence set; Build v0.2 adds fallback normalization from earlier YTD plus complete intervening discrete quarters; it does not synthesize missing periods.

    from pfinance import FinancialDatabase, Margin, revenue_growth, rank_factors, time_series, cross_section, plot_series
    db = FinancialDatabase("Database/financial_statements.sqlite")
    quarters = db.quarters()
    factors = Margin(quarters).compute()
    print(Margin.catalog())
    print(revenue_growth(quarters))
    print(time_series(factors, "002594.SZ", "operating_margin"))
    print(cross_section(factors, "2025-12-31", "operating_margin", comparison_group="nonfinancial"))
    ranks = rank_factors(factors, min_members=2)
    plot_series(factors, "operating_margin", "Output/figures/operating_margin.svg", comparison_group="nonfinancial")
    historical = Margin(db.quarters(as_of="2024-09-01")).compute()

Catalog documents exact formulas. 0.25 represents 25%; current ratio is a multiple. CFO minus absolute cash capex is a levered FCF proxy. Gross profit is reported or derived as revenue − abs(COGS), subject to evidence. Cost/R&D/capex intensities use absolute magnitudes, tax/finance expenses retain source sign (rank disabled because conventions differ). Quarter profit / ending assets or equity is not annualized ROA or ROE. Banks are separately compared: no industrial gross/FCF metrics; net interest income share is not NIM, which needs average interest-earning assets. No mixed reporting scope or currency, no zero/negative denominator, no forward fill.

Rank within period/factor/comparability family; optionally by industry. Mechanical high-is-better default, use ascending=True or CLI --rank-low to prefer lower costs. At least 2 valid members, ties average. The bank group now contains two banks; three nonfinancial companies form a separate comparison group. This five-company universe is only descriptive, not validated alpha. Cross-industry ranks need care.
