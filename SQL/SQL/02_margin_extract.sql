-- SQL equivalent to a subset of Margin. Never coalesce missing inputs to zero.
-- Bank net-revenue comparability is intentionally separate in Python; excludes banks here.
WITH p AS (
 SELECT ticker, company, industry, period_end, currency,
 MAX(CASE WHEN statement='income' AND metric='revenue' THEN value END) AS revenue,
 MAX(CASE WHEN statement='income' AND metric='operating_profit' THEN value END) AS operating_profit,
 MAX(CASE WHEN statement='income' AND metric='net_income' THEN value END) AS net_income,
 MAX(CASE WHEN statement='cashflow' AND metric='operating_cash_flow' THEN value END) AS cfo,
 MAX(CASE WHEN statement='cashflow' AND metric='capex_cash_paid' THEN value END) AS capex
 FROM quarter_facts
 WHERE unit='base' AND LOWER(industry) NOT LIKE '%bank%' AND industry NOT LIKE '%银行%'
 GROUP BY ticker, company, industry, period_end, currency
)
SELECT *, CASE WHEN revenue>0 THEN operating_profit/revenue END AS operating_margin,
          CASE WHEN revenue>0 THEN net_income/revenue END AS net_margin,
          CASE WHEN revenue>0 THEN cfo/revenue END AS operating_cash_flow_margin,
          CASE WHEN revenue>0 THEN (cfo-ABS(capex))/revenue END AS free_cash_flow_margin
FROM p ORDER BY ticker,period_end;
