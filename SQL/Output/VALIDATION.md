# Verified v0.2 build | 2026-12-18 Asia/Shanghai

| Issuer | Stored numeric facts | Income dates* | Balance dates* | Cashflow dates* |
|---|---:|---:|---:|---:|
| BYD | 4,804 | 40 | 40 | 40 |
| Tencent | 3,433 | 40 | 40 | 40 |
| Ping An Bank | 6,668 | 40 | 40 | 40 |
| Meituan | 4,982 | 36 | 33 | 33 |
| China Merchants Bank | 7,299 | 40 | 40 | 40 |
| **Total** | **27,186** | **196/200** | **193/200** | **193/200** |

*Count of fiscal dates with extracted original facts, including annual/H1 facts, not guaranteed discrete-quarter availability or exhaustive statement-line capture. Meituan has 34 non-null quarterly revenue, 33 balance snapshots, 28 quarterly net cash flow observations and 8 quarterly cash capex/FCF observations. FY2016 and FY2017 source facts remain annual. No backfill of missing observations.

- 25,739 normalized quarter/snapshot records; 22,525 non-null.
- 35 margin/ratio definitions plus 2 exact-lag growth factors; 4,376 applicable per-company quarterly factor records, 3,873 calculated, 503 unavailable.
- 193/193 integrated balance-sheet identities within tolerance; CMB 40/40 cash-flow reconciliations including FX; Meituan 34/34 gross profit identities and 28/28 cash flow net-change identities before FX. SQLite PRAGMA integrity_check = ok; Python tests 11/11 passed; 6 SQL queries plus schema.
- Ten SVG time-series charts; example SQL margin extract 116 rows; bank peer SQL extract 80 rows. Latest 2025Q4 rank groups have 3 nonfinancial firms and 2 banks with calculable operating margin / bank net-profit-to-net-revenue, respectively.
- Existing application/site not modified; only Python module tests were executed for v0.2. Prior v0.1 npm check and e2e were unable to complete due to environment IPC/Wrangler errors.
- Original source facts retain disclosure vintage; no fabricated pre-listing quarters or capex. The Meituan capex purchase/prepayment scope differs over time and four quarterly disclosures are rounded. Tencent earlier comparative cash flow and classification changes and Ping An 2020Q3 scope change remain documented in their issuer source notes.
- No prices, returns, valuation, prediction or alpha backtest run. Cross-industry ranking is descriptive.
