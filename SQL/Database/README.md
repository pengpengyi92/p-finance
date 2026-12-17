# Database | Source-linked quarterly financial facts
Each compressed file in `filing_facts/` is an ordinary UTF-8 CSV under gzip. Use Python `pandas.read_csv(path)`, SQLite CLI after decompression, or the supplied SQLAlchemy importer which reads gzip directly. For example, `gzip -dk filing_facts/byd_official_facts.csv.gz` (do not then ingest both copies).

The common schema includes ticker, company, industry, fiscal period end, statement, metric, value, currency, unit, period type, source URL, filing date and where available source page/label/scope. For every numerical row, the source URL points to an issuer filing rather than a commercial dataset. Additional raw metadata is retained in the fact store.

- `financial_facts`: original reported facts by ticker/date/statement/metric/basis/disclosure vintage. Numeric units retained.
- `quarter_facts`: latest resolved, normalized values with state, sources, dates and derivation; may be regenerated as of a cutoff. Missing is not zero.
- Files with canonical and `reported:` / `filing_` line items intentionally include both research-ready aliases and original label-level data. Do not sum canonical and raw facts (they can represent the same disclosure). Source-specific non-core labels may change over time.
- Three statement families, 40 periods per issuer is a **period-coverage** target, not a guarantee of an exhaustive, audited transcription of every line/footnote. Source PDFs and manual review remain authoritative.
- `sources/`: issuer-specific direct URLs, exact filing dates, extraction scripts / diagnostics. Downloads are optional and source terms apply; no raw PDFs or third-party vendor datasets are versioned.
- The SQLite file is generated locally via the CLI and kept out of public Git, along with downloaded PDF caches and unlicensed provider files. Only the filing-based CSV data is used to build the committed output snapshot.
