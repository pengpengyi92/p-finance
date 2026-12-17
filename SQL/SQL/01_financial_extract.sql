-- All three financial statements for latest available canonical quarter values.
-- SQLAlchemy refresh materializes quarter_facts; balance values remain snapshots.
SELECT ticker, company, industry, period_end, statement, metric, value, currency,
       unit, state, disclosed_on, source_url
FROM quarter_facts
ORDER BY ticker, period_end, statement, metric;
