# Tencent fundamental research — initial descriptive card

**Timestamp:** 2026-12-18T02:06:56+08:00  
**Sample:** FY2016–FY2025; consolidated IFRS, CNY millions.

Falsifiable research question: does revenue growth come with improving gross margin
and operating cash conversion over the sample? This is a descriptive comparison,
not a forecast or causal test. The baseline is the 2016 disclosure; the ending
observation is 2025. Data and metric definitions are available in the parent project.

| Metric | 2016 | 2025 |
|---|---:|---:|
| Revenue (CNY million) | 151,938 | 751,766 |
| Gross profit (CNY million) | 84,499 | 422,593 |
| Gross margin | 55.61% | 56.21% |
| Parent net profit (CNY million) | 41,095 | 224,842 |
| CFO (CNY million) | 65,518 | 303,052 |
| Total assets (CNY million) | 395,899 | 2,038,986 |
| CFO less broad asset purchases proxy (CNY million) | 46,764 | 190,177 |

Revenue rose substantially, while the endpoint gross margin is slightly higher than
2016; the annual series shows a lower gross margin in intermediate periods. CFO grew
in absolute terms but cash-conversion comparisons must respect the interest-paid
reclassification. IFRS net profit includes non-operating investments; 2022–2023
profit changes require separate analysis of investment gains and core operations.
The asset-purchases proxy includes intangibles/content and does not equal the
company's reported FCF.

## Reproduce or extend

```sql
SELECT fiscal_year, revenue, revenue_yoy, gross_margin, cash_conversion,
       current_ratio, parent_roe_avg_equity, cfo_less_broad_asset_purchase_proxy
FROM annual_financial_metrics
ORDER BY fiscal_year;
```

The [metrics CSV](annual_metrics.csv) is a generated snapshot of the SQL view.
Ratios are decimal fractions; first-year YoY and average-equity ROE are missing.
Dividing CFO by consolidated net profit avoids mixing entity scopes.
Further studies: revenue segment decomposition, earnings quality, working capital,
capital allocation and buybacks, cash-flow-based valuation, and eventually
point-in-time factor tests. These are proposed research tasks, not completed tests.
