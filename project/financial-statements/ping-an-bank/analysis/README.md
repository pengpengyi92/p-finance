# Ping An Bank — Ten-year fundamental financial analysis

**Timestamp:** 2026-12-18T02:15:43+08:00  
**Sample:** FY2016–2025, reported annual CAS/ASBE data.

## Descriptive baseline

Amounts in CNY million. Margins are calculated from the data, except where otherwise noted.

| Metric | 2016 (bank only) | 2022 (group) | 2025 (group) |
|---|---:|---:|---:|
| Operating revenue | 107,715 | 179,895 | 131,442 |
| Net interest income | 76,411 | 130,130 | 88,021 |
| Net profit | 22,599 | 45,516 | 42,633 |
| Total assets | 2,953,434 | 5,321,514 | 5,925,777 |
| Net profit/revenue | 20.98% | 25.30% | 32.43% |
| Business and admin expense/revenue | 25.97% | 27.45% | 29.06% |
| Pre-impairment operating profit/revenue | 70.83% | 71.59% | 69.97% |
| Total impairment charges/revenue | 43.19% | 39.64% | 30.86% |

Research observation: 2025 revenue and net interest income are lower than 2022,
while absolute profit is lower by much less than revenue. The 2022–2025 impairment
charge share declines, and the cost-to-income ratio rises; these are accounting
observations rather than causal claims. Total assets continue to grow.
The income structure, expense and impairment line items allow a researcher to
decompose this divergence without inventing a generic gross profit metric.

## Margin factors

Defined in [SQL](../metrics.sql) and the Python [Margin class](../margin.py);
derived results are exported in [annual_metrics.csv](annual_metrics.csv).

| Factor | Interpretation |
|---|---|
| net_interest_income_share | Net interest income / operating revenue; not NIM |
| net_fee_income_share | Net fee/commission income / revenue |
| cost_to_income_ratio | Absolute business/admin expense / revenue |
| operating_expense_ratio_before_impairment | Signed operating expense converted to positive charge / revenue |
| pre_impairment_margin | Pre-impairment operating profit / revenue |
| impairment_to_revenue_ratio | Net booked impairment charge converted to charge-positive sign / revenue (negative if net reversal) |
| operating_profit_margin | Operating profit / revenue |
| pretax_margin | Profit before tax / revenue |
| net_profit_margin | Consolidated/standalone net profit / matching revenue |
| cash_flow_margin_descriptive | CFO / revenue; banks' funding and loan movements make this volatile |

The SQL view additionally contains same-scope revenue YoY, net loan carrying
value / deposit carrying value, liability/assets, and two-point average assets
and total equity returns (not management's weighted ROA/ROE; equity includes
other equity instruments). Ratios are decimal fractions, missing denominators
yield null. The 2020 cross-scope transition is excluded from YoY and two-point
average balance denominators; scope continuity does not remove classification
changes (e.g., 2018 new financial instruments and 2020 income reclassification).
CFO can be negative even with positive net profits because banks classify changes
in customer deposits and loans as operating cash flows. The view deliberately
does not synthesize a gross margin, NIM, statutory loan-to-deposit ratio, or FCF.

## Proposed future analysis (not yet performed)

1. Quantify the respective contributions of interest-income, fees, investment
   income, expenses, and credit impairment to changes in annual earnings.
2. Add reported net interest margin, credit risk (NPL ratio and coverage),
   capital adequacy and balance-sheet repricing/maturity indicators from notes.
3. Expand to quarterly point-in-time reports, derive comparable quarterly
   standalone flows from YTD statements, and evaluate factors with publication
   timestamps and observed market data. No alpha or prediction has been tested here.
