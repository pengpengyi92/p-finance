# Fundamental-driven equity SQL module — 2026-12-18 Asia/Shanghai

# Verified build | 2026-12-18 Asia/Shanghai

- Official issuer filings, 3 issuer codes × 40 quarter ends × 3 statement families: 360/360 period slots contain fact(s); not all published line items/notes are captured.
- 14,905 stored reported fact rows (BYD 4,804; Tencent 3,433; Ping An Bank 1,435 canonical plus 5,233 label-level facts). Alias and native-label duplicates may represent the same disclosure; do not sum them.
- 14,686 normalized quarter/snapshot fact records; 13,330 non-null.
- 35 factor definitions plus 2 exact-lag revenue growth factors; 2,760 applicable per-company quarterly factor records, 2,502 calculated, 258 unavailable.
- 120/120 integrated normalized balance-sheet identities within documented numeric tolerance, plus issuer-level source validation notes. SQLite PRAGMA integrity_check = ok. Python tests 10/10 passed. 5 SQL research queries plus schema.
- 9 SVG time-series charts + PNG operating-margin preview; actual SQL margin query returned 80 nonfinancial-company/quarter rows.
- The existing project npm ci succeeded, npm run check stopped at a sandbox IPC permission error; npm run test:e2e could not start Wrangler's local web server (uv_interface_addresses system error). Existing app not modified; not claiming complete repo suite pass. Standalone module tested locally.
- Tencent two earliest cashflow comparative observations for 2018Q1 and 2021Q1 use next-year disclosed values; cash capex unavailable for these two dates. Tencent operating-profit classification changed from Q4 2023 and reported FCF definitions changed historically. Ping An scope changes in 2020Q3; no comparable single-quarter subtraction across a detected scope transition. Refer to issuer notes. Cross-industry ranks descriptive only.
- Real prices, total returns, alpha, forecasting, backtests and investment outcomes: NOT RUN.

See [SQL module](../SQL/README.md). No change to the Deep Funding application or production deployment.
