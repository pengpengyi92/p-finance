-- Exact year-over-year revenue comparisons; prevents skipping missing quarters.
SELECT a.ticker,a.period_end,a.currency,a.value AS revenue,b.value AS prior_year_revenue,
       CASE WHEN b.value>0 THEN a.value/b.value-1 END AS yoy_growth
FROM quarter_facts a LEFT JOIN quarter_facts b
  ON a.ticker=b.ticker AND a.statement=b.statement AND a.metric=b.metric
  AND a.currency=b.currency AND a.unit=b.unit
  AND SUBSTR(a.period_end,6)=SUBSTR(b.period_end,6)
  AND CAST(SUBSTR(a.period_end,1,4) AS INTEGER)=CAST(SUBSTR(b.period_end,1,4) AS INTEGER)+1
WHERE a.statement='income' AND a.metric='revenue' AND a.unit='base'
ORDER BY a.ticker,a.period_end;
