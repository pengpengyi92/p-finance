import csv
import gzip
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from pfinance import FinancialDatabase, Margin, rank_factors, revenue_growth, time_series, cross_section, plot_series


def row(metric,value,period_end="2024-03-31",statement="income",period_type="ytd",ticker="FAKE_A",
        company="Synthetic A",industry="industrial",currency="CNY",unit="million",
        disclosed_on="2024-04-30",source_url="https://example.invalid/synthetic",**kw):
    return dict(ticker=ticker,company=company,industry=industry,period_end=period_end,
                statement=statement,metric=metric,value=value,unit=unit,currency=currency,
                period_type=period_type,source_url=source_url,disclosed_on=disclosed_on,**kw)

def base_rows(ticker="FAKE_A",industry="industrial",revenue=100):
    return [
        row("revenue",revenue,ticker=ticker,industry=industry),
        row("operating_profit",20,ticker=ticker,industry=industry),
        row("cost_of_revenue",-60,ticker=ticker,industry=industry),
        row("net_income",10,ticker=ticker,industry=industry),
        row("operating_cash_flow",30,statement="cashflow",ticker=ticker,industry=industry),
        row("capex_cash_paid",-12,statement="cashflow",ticker=ticker,industry=industry),
        row("total_assets",500,statement="balance",period_type="instant",ticker=ticker,industry=industry),
    ]

class FinancialTests(unittest.TestCase):
    def setUp(self): self.db=FinancialDatabase()

    def test_ytd_annual_to_discrete_and_units(self):
        self.db.ingest_rows([
            row("revenue",10),
            row("revenue",25000,"2024-06-30",unit="thousand",disclosed_on="2024-08-30"),
            row("revenue",45,"2024-09-30",disclosed_on="2024-10-30"),
            row("revenue",90,"2024-12-31",period_type="annual",disclosed_on="2025-03-30"),
            row("total_assets",100,statement="balance",period_type="instant"),
            row("total_assets",110,"2024-06-30",statement="balance",period_type="instant",disclosed_on="2024-08-30"),
        ])
        q=self.db.quarters()
        self.assertEqual(list(q[q.metric=="revenue"].value),[10e6,15e6,20e6,45e6])
        self.assertEqual(list(q[q.metric=="total_assets"].value),[100e6,110e6])
        self.assertEqual(self.db.sql("SELECT COUNT(*) AS n FROM quarter_facts").iloc[0].n,6)

    def test_mixed_discrete_and_cumulative_quarters(self):
        self.db.ingest_rows([
            row("revenue",10,period_type="quarter"),
            row("revenue",25,"2024-06-30",disclosed_on="2024-08-30"),
            row("revenue",20,"2024-09-30",period_type="quarter",disclosed_on="2024-10-30"),
            row("revenue",90,"2024-12-31",period_type="annual",disclosed_on="2025-03-30"),
        ])
        q=self.db.quarters()
        self.assertEqual(list(q.value),[10e6,15e6,20e6,45e6])
        self.assertEqual(q.iloc[-1].state,"derived_cumulative_less_reported_quarters")
        self.assertIn("2024-06-30:ytd",q.iloc[-1].derived_from)
        self.assertIn("2024-09-30:quarter",q.iloc[-1].derived_from)

    def test_missing_prior_and_no_eps_difference(self):
        self.db.ingest_rows([row("revenue",250,"2024-06-30",disclosed_on="2024-08-30"),
                             row("basic_eps",1,unit="CNY/share"),
                             row("basic_eps",3,"2024-06-30",unit="CNY/share",disclosed_on="2024-08-30")])
        d=self.db.quarters()
        self.assertEqual(d.loc[d.metric=="revenue","state"].iloc[0],"missing_prior_ytd")
        self.assertTrue(pd.isna(d.loc[d.metric=="revenue","value"].iloc[0]))
        self.assertEqual(d.loc[(d.metric=="basic_eps")&(d.period_end=="2024-06-30"),"state"].iloc[0],"non_additive_ytd")

    def test_conservative_asof_and_vintage(self):
        self.db.ingest_rows([row("revenue",10),
                             row("revenue",12,source_update_on="2024-12-01"),
                             row("net_income",2,disclosed_on="")])
        self.assertEqual(self.db.quarters(as_of="2024-07-01").iloc[0].value,10e6)
        self.assertEqual(self.db.quarters(as_of="2024-12-01").iloc[0].value,12e6)
        self.assertEqual(len(self.db.quarters(as_of="2024-04-01")),0)
        self.assertEqual(len(self.db.quarters()),2)

    def test_duplicate_vintage_conflicts(self):
        self.assertEqual(self.db.ingest_rows([row("revenue",10),row("revenue",10)])["duplicates"],1)
        with self.assertRaises(ValueError):self.db.ingest_rows([row("revenue",11)])
        self.assertEqual(len(self.db.raw()),1)

    def test_scope_and_nonpositive(self):
        self.db.ingest_rows([row("revenue",10,scope="issuer"),
                             row("revenue",30,"2024-06-30",disclosed_on="2024-08-30",scope="consolidated")])
        q=self.db.quarters()
        self.assertEqual(q.iloc[1].state,"incompatible_prior_scope")
        self.assertEqual(Margin.safe_divide(10,0),(None,"nonpositive_denominator"))
        self.assertEqual(Margin.safe_divide(-10,20),(-.5,"ok"))

    def test_margin_and_bank(self):
        self.db.ingest_rows(base_rows()+base_rows("FAKE_BANK","bank"))
        d=Margin(self.db.quarters()).compute(include_not_applicable=True)
        a=d[d.ticker=="FAKE_A"].set_index("factor")
        b=d[d.ticker=="FAKE_BANK"].set_index("factor")
        self.assertAlmostEqual(a.loc["gross_margin","value"],.4)
        self.assertAlmostEqual(a.loc["operating_margin","value"],.2)
        self.assertAlmostEqual(a.loc["operating_cash_flow_margin","value"],.3)
        self.assertAlmostEqual(a.loc["free_cash_flow_margin","value"],.18)
        self.assertEqual(b.loc["gross_margin","status"],"not_applicable")
        self.assertAlmostEqual(b.loc["bank_net_profit_to_net_revenue","value"],.1)
        self.assertEqual(b.loc["bank_cost_income_ratio","status"],"missing_input:administrative_expense")

    def test_cross_section_and_plot(self):
        self.db.ingest_rows(base_rows()+base_rows("FAKE_B",revenue=150)+base_rows("FAKE_BANK","bank"))
        factors=Margin(self.db.quarters()).compute()
        ranks=rank_factors(factors)
        f=ranks[ranks.factor=="operating_margin"].set_index("ticker")
        self.assertEqual(f.loc["FAKE_A","rank"],1)
        self.assertEqual(f.loc["FAKE_B","rank"],2)
        bank=ranks[ranks.factor=="bank_net_profit_to_net_revenue"]
        self.assertEqual(bank.iloc[0].rank_status,"insufficient_peers")
        self.assertEqual(len(time_series(factors,"FAKE_A","operating_margin")),1)
        self.assertEqual(len(cross_section(factors,"2024-03-31","operating_margin")),2)
        with tempfile.TemporaryDirectory() as td:
            p=plot_series(factors,"operating_margin",Path(td)/"test.svg")
            self.assertGreater(p.stat().st_size,100)

    def test_revenue_growth_exact_quarters(self):
        self.db.ingest_rows([row("revenue",20,"2023-03-31",period_type="quarter",disclosed_on="2023-04-30"),
                             row("revenue",100,"2024-03-31",period_type="quarter"),
                             row("revenue",200,"2024-09-30",period_type="quarter",disclosed_on="2024-10-30")])
        d=revenue_growth(self.db.quarters())
        y=d[(d.factor=="revenue_growth_yoy")&(d.period_end=="2024-03-31")].iloc[0]
        self.assertEqual(y.value,4.0)
        q=d[(d.factor=="revenue_growth_qoq")&(d.period_end=="2024-09-30")].iloc[0]
        self.assertEqual(q.status,"missing_prior_or_current")

    def test_gzip_provenance(self):
        r=row("revenue",10,source_page=3,source_label="synthetic disclosed label")
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"fixture.csv.gz"
            with gzip.open(p,"wt",newline="") as f:
                writer=csv.DictWriter(f,fieldnames=list(r));writer.writeheader();writer.writerow(r)
            self.db.ingest_csv(p)
            self.assertIn('"source_page": "3"',self.db.raw().iloc[0].source_record_json)

    def test_read_only_sql(self):
        self.db.ingest_rows([row("revenue",10)])
        with self.assertRaises(ValueError): self.db.sql("DELETE FROM financial_facts")
        with self.assertRaises(Exception): self.db.sql("WITH x AS (SELECT 1) DELETE FROM financial_facts")
        self.assertEqual(len(self.db.raw()),1)

if __name__=="__main__": unittest.main()
