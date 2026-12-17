-- Bank-only comparability. Revenue is issuer-reported operating/net revenue, not gross sales.
WITH p AS (
 SELECT ticker, company, period_end, currency,
  MAX(CASE WHEN statement='income' AND metric='revenue' THEN value END) AS net_revenue,
  MAX(CASE WHEN statement='income' AND metric='net_income' THEN value END) AS net_income,
  MAX(CASE WHEN statement='income' AND metric='net_interest_income' THEN value END) AS net_interest_income,
  MAX(CASE WHEN statement='income' AND metric='net_fee_income' THEN value END) AS net_fee_income,
  MAX(CASE WHEN statement='income' AND metric='administrative_expense' THEN value END) AS business_and_admin_expense
 FROM quarter_facts WHERE unit='base' AND LOWER(industry) LIKE '%bank%'
 GROUP BY ticker, company, period_end, currency
)
SELECT *,
 CASE WHEN net_revenue>0 THEN net_income/net_revenue END AS net_profit_to_net_revenue,
 CASE WHEN net_revenue>0 THEN net_interest_income/net_revenue END AS net_interest_income_share,
 CASE WHEN net_revenue>0 THEN net_fee_income/net_revenue END AS net_fee_income_share,
 CASE WHEN net_revenue>0 THEN ABS(business_and_admin_expense)/net_revenue END AS cost_income_ratio
FROM p ORDER BY period_end,ticker;
