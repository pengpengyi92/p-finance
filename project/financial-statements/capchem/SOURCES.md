# Primary sources

Five company filings as published on CNINFO. PDF page indices below are 1-based
physical PDF pages, not printed report page numbers. SHA-256 hashes are in
`source_manifest.csv`.

| Reporting year | Years extracted | Source | Balance sheet | Profit statement | Cash flow |
|---|---|---|---|---|---|
| 2017 | 2016–2017 | [Audited financial statements](https://static.cninfo.com.cn/finalpage/2018-03-27/1204519600.PDF) | 8–9 | 10–11 | 14–15 |
| 2019 | 2018–2019 | [Annual report](https://static.cninfo.com.cn/finalpage/2020-04-24/1207586823.PDF) | 89–92 | 95–98 | 100–102 |
| 2021 | 2020–2021 | [Annual report](https://static.cninfo.com.cn/finalpage/2022-03-29/1212707279.PDF) | 104–107 | 109–112 | 114–116 |
| 2023 | 2022–2023 | [Audited financial statements](https://static.cninfo.com.cn/finalpage/2024-04-02/1219493133.PDF) | 10–12 | 13–14 | 17–18 |
| 2025 | 2024–2025 | [Audited financial statements](https://static.cninfo.com.cn/finalpage/2026-03-24/1225026298.PDF) | 10–12 | 13–14 | 17–18 |

To regenerate the canonical facts, download each PDF as `YEAR.pdf` to a
temporary source directory; run `pdftotext -layout YEAR.pdf YEAR.txt` for each
and run `python normalize.py /path/to/source_directory` from this folder.
The parser uses physical page spans, two aligned numeric columns, explicit
source-label aliases and manual wrap normalization. It skips blank cells and
maps displayed dashes to zero. The source PDF files themselves are not republished.
Run the build and exact reconciliation test before using regenerated data.

The fiscal year derives from the reporting-year column rather than the
publication date. Even fiscal years are the comparative data in the subsequent
report. No intra-year original-vintage time series is claimed.
