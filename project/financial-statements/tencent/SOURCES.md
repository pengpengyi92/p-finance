# Source ledger and reporting conventions

Accessed 2026-12-18 (Asia/Shanghai). Primary issuer filings, not third-party data vendor exports.
[Issuer financial-report index](https://www.tencent.com/index.php/zh-cn/investors/financial-reports.html).

| Financial periods | Main report vintage | Supplemental source |
|---|---|---|
| 2016–2017 | [2017 annual report](https://static.www.tencent.com/storage/uploads/2019/11/09/cdb07cc0cb662de41d86d18a5180ecee.pdf) | [2017 annual results](https://static.www.tencent.com/storage/uploads/2019/11/09/15d762dc32de41391f264d30a626b506.PDF) |
| 2018–2019 | [2019 annual report](https://static.www.tencent.com/uploads/2020/04/02/ed18b0a8465d8bb733e338a1abe76b73.pdf) | none |
| 2020–2021 | [2021 annual report](https://static.www.tencent.com/uploads/2022/04/07/7c31a327fb1c068906b70ba7ebede899.PDF) | [2021 annual results](https://static.www.tencent.com/uploads/2022/03/23/d5231df5649ef4a97990d3ac1c20bb69.pdf) |
| 2022–2023 | [2023 annual report](https://static.www.tencent.com/uploads/2024/04/08/e95c902973fc282be3b3e285c6245281.pdf) | [2023 annual results](https://static.www.tencent.com/uploads/2024/03/20/e97780d55ee91eeced4e2b602fc62651.pdf); [official filing reproducing the 2023 report](https://static.www.tencent.com/uploads/2025/09/16/ec455a8989ba1c03aa2bafe97de0618d.pdf) |
| 2024–2025 | [2025 annual report](https://static.www.tencent.com/uploads/2026/04/09/62d786fcf3d3c8cb7e54791ee95439ac.pdf) | [2025 annual results](https://static.www.tencent.com/uploads/2026/03/18/c5a080d9b669f63b4e55182acee96bc2.pdf) |

All three CSVs include the exact page fragment. Data were transcribed from publicly
indexed official filing tables; publisher PDF downloads returned a web challenge in
the execution environment, so no PDF binaries or whole-report hashes were saved.
Line-item identifiers are original normalized identifiers, with no prose from reports.

### Changes and caveats

- 2017 report classified income from certain services under other revenue; no retrospective synthetic FinTech breakdown was created.
- 2019 report, income statement note 5: 2018 segment presentation revised. 2019 report, note 2.2: interest paid classified as financing, rather than operating cash flow, with 2018 comparisons revised. 2016–2017 CFO is on the older basis.
- 2022 and 2023 operating-profit figures are from the 2023 report (note 2.2). Interest income and selected investment-related items move below operating profit. 2016–2021 operating profit is taken on its older reported basis, not recalculated.
- 2024 and 2025 disclosure uses marketing services rather than the older advertising line. Preserve the separate identifiers.
- IFRS 9 and IFRS 16 introduce additional classification changes in investments/leases; no retrospective harmonization is implied.
- `ppe_cip_property_purchases` includes PP&E, construction in progress, and investment properties; 2025 wording also includes prepayments. `intangible_purchases` includes cash payments for intangibles (including content), so the broad CFO-minus-asset-purchases metric is **a research proxy**, not Tencent management-defined free cash flow or capital expenditure.
- When absence of a line is explicitly reported as a dash we encode 0; when the source has no separate line, the observation is absent. For 2021/2020 there is no separately presented current notes payable row in the cited table; no value is fabricated.
- No prices, trading dates, exact per-fact release timestamps, data vendor license, or point-in-time backfill are claimed. Any forward analysis must establish its own time-availability dataset.
