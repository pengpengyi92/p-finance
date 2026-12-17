"""Reproducible ingestion, fact identity and bank-margin regression tests."""
import tempfile
from pathlib import Path
import unittest
from sqlalchemy import create_engine, select, func, text
from sqlalchemy.orm import Session
from build_database import build, ROOT
from models import STATEMENT_MODELS, IncomeStatement, BalanceSheet, CashFlowStatement
from validate import validate
from margin import Margin

class TestDatabase(unittest.TestCase):
    def test_rebuild_and_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"test.sqlite"
            build(path)
            build(path)
            rebuilt=create_engine("sqlite:///"+str(path))
            snapshot=create_engine("sqlite:///"+str(ROOT/"data"/"ping_an_bank.sqlite"))
            try:
                self.assertEqual(validate(rebuilt),validate(snapshot))
                with Session(rebuilt) as a, Session(snapshot) as b:
                    for cls in STATEMENT_MODELS:
                        with (ROOT/"data"/(cls.__tablename__+".csv")).open(encoding="utf-8") as source:
                            expected=sum(1 for _ in source)-1
                        self.assertEqual(a.scalar(select(func.count()).select_from(cls)),expected)
                        cols=list(cls.__table__.columns)
                        query=select(*cols).order_by(*cls.__table__.primary_key.columns)
                        self.assertEqual(a.execute(query).all(),b.execute(query).all())
                    def value(cls,item,year=2025):
                        q=select(cls.value).where(cls.fiscal_year==year, cls.line_item==item)
                        return a.scalar(q)
                    self.assertEqual(value(IncomeStatement,"revenue"),131442)
                    self.assertEqual(value(IncomeStatement,"net_profit"),42633)
                    self.assertEqual(value(BalanceSheet,"total_assets"),5925777)
                    self.assertEqual(value(CashFlowStatement,"cfo"),315858)
                    self.assertEqual(value(IncomeStatement,"revenue",2016),107715)
                with rebuilt.connect() as conn:
                    rows=conn.execute(text("SELECT * FROM annual_financial_metrics ORDER BY fiscal_year")).mappings().all()
                    self.assertEqual(len(rows),10)
                    for row in rows:
                        self.assertIsNotNone(row["net_loans"])
                        self.assertIsNotNone(row["customer_deposits"])
                        for field,value in Margin(row).calculate().items():
                            if value is None: self.assertIsNone(row[field])
                            else: self.assertAlmostEqual(float(value),row[field],places=12)
                            self.assertIsNotNone(value)
                    self.assertIsNone(rows[0]["revenue_yoy_same_scope"])
                    self.assertIsNone(rows[4]["revenue_yoy_same_scope"]) # 2020 group-scope transition
                    self.assertAlmostEqual(rows[-1]["cost_to_income_ratio"],.2906,places=4)
                    self.assertAlmostEqual(rows[-1]["net_profit_margin"],42633/131442,places=12)
                    self.assertIsNone(Margin.ratio(1,0))
                    self.assertIsNone(Margin.ratio(None,1))
            finally:
                rebuilt.dispose()
                snapshot.dispose()

if __name__=="__main__":
    unittest.main()
