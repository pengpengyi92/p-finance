"""Regression tests for repeatable ingestion and source-linked accounting."""
import tempfile
import unittest
from pathlib import Path
from sqlalchemy import create_engine, text, select, func
from sqlalchemy.orm import Session
from build_database import build, ROOT
from models import STATEMENT_MODELS, IncomeStatement
from validate import validate

class TestDatabase(unittest.TestCase):
    def test_rebuild_and_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"test.sqlite"
            build(path)
            build(path)
            rebuilt=create_engine("sqlite:///"+str(path))
            snapshot=create_engine("sqlite:///"+str(ROOT/"data"/"tencent.sqlite"))
            try:
                self.assertEqual(validate(rebuilt),229)
                self.assertEqual(validate(snapshot),229)
                with Session(rebuilt) as a, Session(snapshot) as b:
                    for model,expected in zip(STATEMENT_MODELS,(212,532,464)):
                        self.assertEqual(a.scalar(select(func.count()).select_from(model)),expected)
                        fields=[c for c in model.__table__.columns]
                        query=select(*fields).order_by(*model.__table__.primary_key.columns)
                        self.assertEqual(a.execute(query).all(),b.execute(query).all())
                    q=select(IncomeStatement.value).where(IncomeStatement.fiscal_year==2025,IncomeStatement.line_item=="revenue")
                    self.assertEqual(a.scalar(q),751766)
                with rebuilt.connect() as conn:
                    self.assertEqual(conn.execute(text("SELECT COUNT(*) FROM annual_financial_metrics")).scalar_one(),10)
                    self.assertEqual(conn.execute(text("SELECT cfo FROM annual_financial_metrics WHERE fiscal_year=2025")).scalar_one(),303052)
            finally:
                rebuilt.dispose()
                snapshot.dispose()

if __name__=="__main__":
    unittest.main()
