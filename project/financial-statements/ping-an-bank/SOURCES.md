# Source ledger — Ping An Bank (000001.SZ)

**Access date:** 2026-12-18 (Asia/Shanghai). All facts come from issuer filings hosted by the Shenzhen exchange's designated disclosure platform CNINFO. The downloaded files were directly inspected, using extracted text and rendered PDF pages as needed. The [source manifest](source_manifest.csv) gives verified file hashes, byte sizes, used PDF pages and observation counts. Every CSV row includes a direct PDF page locator, using the actual one-indexed PDF page number.

| Reporting vintage | Source(s) | Periods and scope |
|---|---|---|
| 2017 | [Audited financial statements](https://static.cninfo.com.cn/finalpage/2018-03-15/1204477154.PDF) | 2016–2017 bank-only |
| 2019 | [Audited financial statements](https://static.cninfo.com.cn/finalpage/2020-02-14/1207305489.PDF) | 2018–2019 bank-only |
| 2021 | [Audited financial statements](https://static.cninfo.com.cn/finalpage/2022-03-10/1212533359.PDF) | 2020–2021 consolidated group |
| 2023 | [Audited financial statements](https://static.cninfo.com.cn/finalpage/2024-03-15/1219306492.PDF), [annual report](https://static.cninfo.com.cn/finalpage/2024-03-15/1219306493.PDF) | 2022–2023 consolidated group |
| 2025 | [Annual report](https://static.cninfo.com.cn/finalpage/2026-03-21/1225022887.PDF), [audited financial statements](https://static.cninfo.com.cn/finalpage/2026-03-21/1225022889.PDF) | 2024–2025 consolidated group |

The numerical facts and original code/analysis are provided; no annual report binaries or proprietary narrative are redistributed. Public disclosure does not license the underlying PDF documents under this repository's code license.

## Scope, units and comparison periods

2016–2019 use the Bank's standalone statements; from 2020 the selected statements cover the Bank and subsidiaries (Ping An Wealth Management began operating in 2020; [2021 financial statements PDF p27](https://static.cninfo.com.cn/finalpage/2022-03-10/1212533359.PDF#page=27)). This is Ping An Bank, not Ping An Insurance Group. The report year is part of the fact primary key. The even years are comparison columns of the subsequent report; current-year/previous-year presentation and scope are explicitly recorded.

The 2017 and 2019 audited statements indicate re-presentation of certain prior-year numbers ([2017 p124](https://static.cninfo.com.cn/finalpage/2018-03-15/1204477154.PDF#page=124); [2019 p136](https://static.cninfo.com.cn/finalpage/2020-02-14/1207305489.PDF#page=136)). The 2021 report explains selected comparative adjustments, including classification of 2020 credit-card installment fee income as interest income ([2021 p171](https://static.cninfo.com.cn/finalpage/2022-03-10/1212533359.PDF#page=171)). The 2023 annual report (PDF page 291) and 2025 audit report (PDF page 178) also note selected comparison presentation adjustments; a comparative annotation is report-level and does not claim every individual line was restated. These are retrospective reported data, not historical as-of-date investor observations.
The presentation fields identify current-year facts, selected prior-year comparisons,
a report-level comparison presentation note or specific comparative credit-card income
reclassification. The labels do not claim that every value changed.

2018 adoption of new financial instrument standards changes the investment categories and accrued-interest presentation; the old and new categories are preserved. Lease accounting introduces new lines beginning 2019. No retroactive harmonization has been applied to create artificially comparable time series.

## Statement conventions

- Income revenue (营业收入) is bank operating income; interest and commission incomes are netted with their corresponding signed expense rows for revenue aggregation. Investment income may include subcomponents (e.g., associates and derecognition gains), which must not be double-counted. Operating expense is pre-impairment; impairment is then deducted. OCI and total comprehensive income are separately preserved, with attributable net profit sourced from the notes. EPS is CNY/share.
- Assets/liabilities are presented in the disclosed bank liquidity-based order, not industrial current/noncurrent sections. `equity_detail` (preference shares, perpetual bonds) is a subcomponent of other equity instruments; exclude from additive equity sums. No separately published parent-equity/NCI balance has been fabricated.
- `loans_and_advances_to_customers` is the accounting carrying value of loans after impairment, not gross loan principal; `customer_deposits` is the statement carrying balance, which can include accrued interest. The accounting net-loan/deposit ratio is not the regulator's or management's disclosed deposit-loan ratio.
- Cash inflow/outflow subtotals are included along with details and net cash flow. Exclude subtotals from detail aggregation. Unlike Tencent, the disclosed net cash change includes the FX effect: CFO + CFI + CFF + FX = net cash change. Cash equivalents differ from cash and central bank balances on the balance sheet. Principal direct-method statements are included; the separate supplementary indirect-method profit-to-CFO reconciliation is outside this snapshot.
- `capex_long_term_assets` includes cash used for purchase of fixed assets, intangibles and other long-term assets. Changes in customer deposits, loans and interbank positions enter the Bank's reported operating cash flows. A generic non-financial-company free cash-flow or cash-conversion interpretation is inappropriate.

The 307 exact checks verify transcription consistency within the financial statements, including all balance-sheet components and equity-tool details, income/OCI arithmetic, cash subtotals/roll-forward, and numeric annual cash balance continuity. They do not replace an independent audit. Individual source page citations enable verification.

**Point-in-time limitation:** retrospective paired comparisons and reclassification notes cannot establish when each value was publicly available to a trading model. Add release timestamps, contemporaneous original report vintages, revision history, and market data before any backtest.
