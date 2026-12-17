"""Command line entry point; never downloads or spends resources implicitly."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from .db import FinancialDatabase
from .margin import Margin
from .analysis import plot_series, rank_factors, revenue_growth


def _paths(inputs):
    for name in inputs:
        p=Path(name)
        if p.is_file(): yield p
        elif p.is_dir(): yield from sorted([*p.rglob("*.csv"), *p.rglob("*.csv.gz")])
        else: raise FileNotFoundError(name)


def main(argv=None):
    p=argparse.ArgumentParser(prog="pfinance")
    sub=p.add_subparsers(dest="command",required=True)
    load=sub.add_parser("ingest",help="load normalized financial fact CSVs")
    load.add_argument("--db",required=True);load.add_argument("inputs",nargs="+")
    run=sub.add_parser("analyze",help="export quarter facts, margin/growth factors, ranks and optional charts")
    run.add_argument("--db",required=True);run.add_argument("--output",required=True)
    run.add_argument("--as-of",help="YYYY-MM-DD; excludes unknown/future source availability dates")
    run.add_argument("--plot",nargs="*",default=[])
    run.add_argument("--svg",action="store_true")
    run.add_argument("--rank-low",nargs="*",default=[],help="factors for which lower values receive rank 1")
    sql=sub.add_parser("query",help="execute read-only SQL file against latest refreshed quarter_facts")
    sql.add_argument("--db",required=True);sql.add_argument("--sql",required=True);sql.add_argument("--csv",required=True)
    args=p.parse_args(argv)
    if args.command=="ingest":
        db=FinancialDatabase(args.db)
        counts={"inserted":0,"duplicates":0}
        files=list(_paths(args.inputs))
        if not files: raise ValueError("no CSV files found")
        for f in files:
            result=db.ingest_csv(f,refresh=False)
            print(json.dumps({"file":str(f),**result},ensure_ascii=False))
            for k,v in result.items(): counts[k]+=v
        q=db.refresh_quarters()
        print(json.dumps({**counts,"quarter_facts":q}))
    elif args.command=="analyze":
        db=FinancialDatabase(args.db)
        out=Path(args.output);out.mkdir(parents=True,exist_ok=True)
        quarters=db.quarters(as_of=args.as_of)
        quarters.to_csv(out/"quarter_facts.csv",index=False)
        margin=Margin(quarters)
        factors=pd.concat([margin.compute(),revenue_growth(quarters)],ignore_index=True)
        factors.to_csv(out/"fundamental_factors.csv",index=False)
        margin.catalog().to_csv(out/"factor_catalog.csv",index=False)
        high=factors.loc[~factors.factor.isin(args.rank_low)]
        low=factors.loc[factors.factor.isin(args.rank_low)]
        ranks=pd.concat([rank_factors(high),rank_factors(low,ascending=True)],ignore_index=True)
        ranks.to_csv(out/"cross_sectional_ranks.csv",index=False)
        coverage=(quarters.groupby(["ticker","statement","state"],dropna=False).size()
                  .rename("fact_count").reset_index())
        coverage.to_csv(out/"coverage.csv",index=False)
        for factor in args.plot:
            subset=factors.loc[factors.factor==factor]
            for group in subset.comparison_group.unique():
                # All-missing factors remain in the factor output, but produce no empty chart.
                g=subset[subset.comparison_group==group]
                if not ((g.status=="ok")&g.value.notna()).any(): continue
                ext="svg" if args.svg else "png"
                plot_series(factors,factor,out/"figures"/f"{factor}_{group}.{ext}",comparison_group=group)
        print(json.dumps({"as_of":args.as_of,"quarter_facts":len(quarters),"factors":len(factors),"valid_factors":int((factors.status=="ok").sum()),"output":str(out)}))
    else:
        db=FinancialDatabase(args.db)
        result=db.sql(Path(args.sql).read_text())
        path=Path(args.csv);path.parent.mkdir(parents=True,exist_ok=True);result.to_csv(path,index=False)
        print(json.dumps({"rows":len(result),"output":str(path)}))

if __name__=="__main__": main()
