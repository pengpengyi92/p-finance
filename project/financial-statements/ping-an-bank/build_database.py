"""Build a reproducible public SQLite snapshot from the three canonical CSVs."""
import argparse
import csv
from decimal import Decimal
from pathlib import Path
import tempfile
from sqlalchemy import create_engine, select, text
from sqlalchemy.orm import Session
from models import Base, STATEMENT_MODELS
from validate import validate

ROOT=Path(__file__).resolve().parent
def build(destination: Path):
    destination=destination.resolve()
    destination.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        staging=Path(tmp)/"build.sqlite"
        engine=create_engine("sqlite:///"+str(staging))
        try:
            Base.metadata.create_all(engine)
            counts={}
            with Session(engine) as session:
                for cls in STATEMENT_MODELS:
                    path=ROOT/"data"/(cls.__tablename__+".csv")
                    with path.open(encoding="utf-8",newline="") as f:
                        records=list(csv.DictReader(f))
                    for r in records:
                        r["fiscal_year"]=int(r["fiscal_year"])
                        r["report_year"]=int(r["report_year"])
                        r["value"]=Decimal(r["value"])
                        session.add(cls(**r))
                    counts[cls.__tablename__]=len(records)
                session.commit()
            checks=validate(engine)
            with engine.begin() as conn:
                conn.exec_driver_sql((ROOT/"metrics.sql").read_text(encoding="utf-8"))
                assert conn.execute(text("SELECT COUNT(*) FROM annual_financial_metrics")).scalar_one()==10
            print(f"Imported {counts}; {checks} reconciliation checks passed")
        finally:
            engine.dispose()
        staging.replace(destination)
    return destination

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--output", type=Path,default=ROOT/"data"/"ping_an_bank.sqlite")
    args=p.parse_args()
    print(build(args.output))
