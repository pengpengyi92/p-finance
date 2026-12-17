# P-Finance — Company Financial Statements & Research

A reusable public fundamental research data foundation. Separate factual statement data,
SQLAlchemy models, SQLite snapshots and derived research output from private workflows.

## Companies

| Issuer | Coverage | Project |
|---|---|---|
| Tencent Holdings (0700.HK) | FY2016–FY2025 consolidated IFRS, three statements | [Tencent database and analysis](tencent/) |
| Ping An Bank (000001.SZ) | FY2016–FY2025 CAS/ASBE, three statements (bank-only then consolidated group) | [Ping An Bank database and analysis](ping-an-bank/) |
| Shenzhen Capchem Technology (300037.SZ) | FY2016–FY2025 consolidated CAS/ASBE, three statements | [Capchem database and analysis](capchem/) |

## Contributing new companies

Use an issuer subfolder with source-linked CSVs for the three principal statements,
a source ledger, a reproducible SQLAlchemy/SQLite build, and a separate analysis directory.
Retain reported vs comparative vintages, original reporting currency and explicit units.
Keep source facts separate from estimates and derived factors. Require exact balance sheet
and cash-flow reconciliations. Before any alpha study, add a point-in-time publication and
market-price history; this project does not yet provide a trading-ready data service.
