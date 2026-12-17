-- Show actual period coverage and missing derivations. Counts are not statements-completeness certification.
SELECT ticker, statement, COUNT(DISTINCT period_end) AS dates_seen,
       COUNT(*) AS fact_count, SUM(CASE WHEN value IS NULL THEN 1 ELSE 0 END) AS null_facts,
       MIN(period_end) AS first_period, MAX(period_end) AS last_period
FROM quarter_facts
GROUP BY ticker,statement ORDER BY ticker,statement;
