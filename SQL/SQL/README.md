# SQL

Read-only extraction, nonfinancial subset margin calculations, actual period coverage, exact-date YoY revenue comparisons, raw source/vintage audit. SQL uses latest view; historical date filter belongs in Python. SQL extracts are preliminary descriptive queries; Python factor layer applies reporting-scope and denominator safeguards.

`06_bank_peer_comparison.sql` extracts bank-only profit-to-net-revenue, net interest/fee income shares and cost-income ratio without substituting zero for missing facts.
