"""Coverage audit for selected filing-derived facts. Missing data remains missing."""
from __future__ import annotations
import argparse,csv,json,sqlite3
from pathlib import Path
from collections import Counter,defaultdict

PERIODS=[f'{year}-{month}' for year in range(2016,2026) for month in ('03-31','06-30','09-30','12-31')]
STATEMENTS=('income','balance','cashflow')
CORE={'income':('revenue','operating_profit','net_income','parent_net_income'),
      'balance':('total_assets','total_liabilities','total_equity'),
      'cashflow':('operating_cash_flow','investing_cash_flow','financing_cash_flow','capex_cash_paid')}
def audit(db):
    with sqlite3.connect(db) as con:
        con.row_factory=sqlite3.Row
        raw=[dict(x) for x in con.execute('select * from financial_facts')]
        qfacts=[dict(x) for x in con.execute('select * from quarter_facts')]
    universe=sorted({(r['ticker'],r['company']) for r in raw})
    matrix=[]; groups=[]
    for ticker,company in universe:
        for statement in STATEMENTS:
            records=[r for r in raw if r['ticker']==ticker and r['statement']==statement]
            valid=[r for r in records if r['value'] is not None]
            dates={r['period_end'] for r in valid}
            groups.append(dict(ticker=ticker,company=company,statement=statement,reported_fact_rows=len(records),
                        dates_with_at_least_one_fact=len(dates.intersection(PERIODS)),expected_dates=40,
                        distinct_metrics=len({r['metric'] for r in valid}),
                        missing_dates=sorted(set(PERIODS)-dates)))
            for date in PERIODS:
                rr=[r for r in valid if r['period_end']==date]
                qr=[r for r in qfacts if r['ticker']==ticker and r['statement']==statement and r['period_end']==date and r['value'] is not None]
                matrix.append(dict(ticker=ticker,company=company,period_end=date,statement=statement,
                    reported_fact_count=len(rr),quarter_fact_count=len(qr),missing_core_metrics=';'.join(sorted(set(CORE[statement])-{r['metric'] for r in qr}))))
    # Balance identity: normalized quarter values, no tolerance used to revise facts.
    balances=defaultdict(dict)
    for r in qfacts:
        if r['statement']=='balance' and r['value'] is not None and r['metric'] in CORE['balance']:
            balances[(r['ticker'],r['period_end'])][r['metric']]=(r['value'],r['currency'])
    identities=[]
    for (tick,date),vals in sorted(balances.items()):
        if set(vals)!=set(CORE['balance']) or len({v[1] for v in vals.values()})!=1: continue
        a,l,e=[vals[k][0] for k in CORE['balance']]
        residual=a-l-e;tolerance=max(3_000_000, abs(a)*1e-5)
        identities.append(dict(ticker=tick,period_end=date,residual=residual,tolerance=tolerance,within_tolerance=abs(residual)<=tolerance))
    return dict(window='2016Q1–2025Q4',companies=len(universe),raw_fact_rows=len(raw),quarter_fact_rows=len(qfacts),
                quarter_fact_nonnull=sum(r['value'] is not None for r in qfacts),
                coverage=groups,balance_identity_checks=identities,
                boundary='Coverage means at least one extracted line item, not complete line-by-line statements. Missing metrics are not zero; bank-specific metrics may be structurally inapplicable.'),matrix

def main():
    p=argparse.ArgumentParser();p.add_argument('database',type=Path);p.add_argument('output',type=Path);args=p.parse_args()
    d,m=audit(args.database);args.output.mkdir(parents=True,exist_ok=True)
    (args.output/'coverage.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
    with (args.output/'coverage_by_period.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(m[0]) if m else ['ticker','company','period_end','statement','reported_fact_count','quarter_fact_count','missing_core_metrics']); w.writeheader();w.writerows(m)
    print(json.dumps({k:v for k,v in d.items() if k not in ('balance_identity_checks','coverage')},ensure_ascii=False))
if __name__=='__main__': main()
