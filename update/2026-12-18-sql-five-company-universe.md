# P Finance SQL v0.2 — Five-company research universe
**Date:** 2026-12-18 Asia/Shanghai

Added Meituan (3690.HK) and China Merchants Bank (600036.SH) to the existing three-company Fundamental-Driven Equity Research module. All four modules continue to interact: Database (issuer-sourced CSV/SQLite), Python (pfinance), SQL (queries), Output (factors, ranks and SVG figures).

27,186 source-linked numeric rows; 25,739 normalized records; 4,376 factor records, 3,873 valid; 11/11 unit tests; 193/193 available balance identities. Bank and nonfinancial comparisons remain separate. Meituan pre-IPO financial history is partial, with annual facts retained in source basis. See SQL/Output/VALIDATION.md and issuer provenance notes.
