import csv
from pathlib import Path
from decimal import Decimal
import tempfile
import unittest
from sqlalchemy import create_engine, select, text
from sqlalchemy.orm import Session
from build_database import build
from models import STATEMENT_MODELS, IncomeStatement
from margin import Margin
from validate import validate
ROOT=Path(__file__).resolve().parent
class Tests(unittest.TestCase):
    def test_build_and_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest=build(Path(tmp)/'test.sqlite')
            e=create_engine('sqlite:///'+str(dest))
            self.assertEqual(validate(e),276)
            with Session(e) as s:
                for model in STATEMENT_MODELS:
                    with (ROOT/'data'/f'{model.__tablename__}.csv').open(encoding='utf8',newline='') as f:
                        rows=list(csv.DictReader(f))
                    actual=s.scalars(select(model)).all()
                    self.assertEqual(len(actual),len(rows))
                    keys={(x.ticker,x.fiscal_year,x.section,x.line_item,x.report_year):x for x in actual}
                    for r in rows:
                        x=keys[r['ticker'],int(r['fiscal_year']),r['section'],r['line_item'],int(r['report_year'])]
                        self.assertEqual(x.value,Decimal(r['value']))
                        self.assertEqual(x.source_url,r['source_url'])
                r=s.scalar(select(IncomeStatement).where(IncomeStatement.fiscal_year==2025,IncomeStatement.line_item=='revenue'))
                self.assertEqual(r.value,Decimal('9639167832.52'))
                for y in range(2016,2026):
                    orm=Margin(s).annual(y)
                    sql=s.execute(text('SELECT * FROM annual_financial_metrics WHERE fiscal_year=:y'),{'y':y}).mappings().one()
                    for k,v in orm.items():
                        if v is None: self.assertIsNone(sql[k])
                        else: self.assertAlmostEqual(float(v),sql[k],delta=max(1e-9,abs(float(v))*1e-12))
                self.assertIsNone(Margin(s).annual(2017)['rd_intensity'])
            e.dispose()
if __name__=='__main__': unittest.main()
