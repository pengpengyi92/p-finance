import csv
from pathlib import Path
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session
from margin import Margin
ROOT=Path(__file__).resolve().parent
if __name__=='__main__':
    e=create_engine('sqlite:///'+str(ROOT/'data/capchem.sqlite'))
    with Session(e) as s:
        factors=[Margin(s).annual(y) for y in range(2016,2026)]
    with (ROOT/'analysis/annual_factors.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(factors[0]));w.writeheader();w.writerows(factors)
    with e.connect() as c:
        rows=[dict(x) for x in c.execute(text('SELECT * FROM annual_financial_metrics ORDER BY fiscal_year')).mappings()]
    with (ROOT/'analysis/annual_metrics.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
