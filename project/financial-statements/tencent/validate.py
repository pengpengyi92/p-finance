"""Fail closed on missing years, inconsistent totals or ambiguous presentations."""
from collections import defaultdict
from sqlalchemy import select, text
from sqlalchemy.orm import Session
from models import STATEMENT_MODELS

def validate(engine):
    facts = defaultdict(dict)
    with Session(engine) as session:
        for model in STATEMENT_MODELS:
            for row in session.scalars(select(model)):
                assert row.source_url.startswith("https://static.www.tencent.com/") and "#page=" in row.source_url
                assert row.ticker == "0700.HK"
                assert row.report_year in (2017,2019,2021,2023,2025)
                assert row.report_year - row.fiscal_year in (0, 1)
                assert row.unit == ("CNY_per_share" if row.line_item.startswith("eps_") else "CNY_million")
                if row.unit == "CNY_million":
                    assert row.value == row.value.to_integral_value()
                group = facts[(row.fiscal_year,model.__tablename__,row.section)]
                assert row.line_item not in group, "Ambiguous selected vintage"
                group[row.line_item] = row.value
    years = {key[0] for key in facts}
    assert years == set(range(2016, 2026))
    checked = []
    def check(year, name, lhs, rhs):
        assert lhs == rhs, f"{year} {name}: {lhs} != {rhs}"
        checked.append((year, name))
    for y in sorted(years):
        def g(table,section):
            return facts[(y,table,section)]
        i = g("income_statement","income")
        check(y,"segment revenue",sum(v for k,v in i.items() if k.startswith("revenue_")),i["revenue"])
        check(y,"gross profit",i["revenue"]+i["cost_of_revenue"],i["gross_profit"])
        above = i["interest_income"] if y<=2021 else 0
        below = i["interest_income"]+i["investment_gains_net"] if y>=2022 else 0
        check(y,"operating profit",i["gross_profit"]+i["selling_marketing_expense"]+i["general_admin_expense"]+i["other_gains_net"]+above,i["operating_profit"])
        check(y,"pretax profit",i["operating_profit"]+i.get("finance_costs",i.get("finance_costs_net",0))+i["associate_jv_profit"]+below,i["profit_before_tax"])
        check(y,"net profit",i["profit_before_tax"]+i["income_tax_expense"],i["net_profit"])
        check(y,"profit attribution",i["parent_net_profit"]+i["nci_profit"],i["net_profit"])
        b = {s:g("balance_sheet",s) for s in ("noncurrent_assets","current_assets","equity","noncurrent_liabilities","current_liabilities")}
        for s in ("noncurrent_assets","current_assets","noncurrent_liabilities","current_liabilities"):
            v=b[s]
            check(y,s,sum(x for k,x in v.items() if not k.startswith("total_")),v["total_"+s])
        e=b["equity"]
        check(y,"parent equity",sum(v for k,v in e.items() if k not in ("parent_equity","nci_equity","total_equity")),e["parent_equity"])
        check(y,"total equity",e["parent_equity"]+e["nci_equity"],e["total_equity"])
        a=b["current_assets"]; l=b["current_liabilities"]
        check(y,"assets",a["total_current_assets"]+b["noncurrent_assets"]["total_noncurrent_assets"],a["total_assets"])
        check(y,"liabilities",l["total_current_liabilities"]+b["noncurrent_liabilities"]["total_noncurrent_liabilities"],l["total_liabilities"])
        check(y,"accounting equation",l["total_liabilities"]+e["total_equity"],a["total_assets"])
        check(y,"reported balance",l["total_equity_liabilities"],a["total_assets"])
        c={s:g("cash_flow_statement",s) for s in ("operating","investing","financing","cash_reconciliation")}
        for s,k in (("operating","cfo"),("investing","cfi"),("financing","cff")):
            check(y,s,sum(v for item,v in c[s].items() if item!=k),c[s][k])
        r=c["cash_reconciliation"]
        check(y,"cash flow change",c["operating"]["cfo"]+c["investing"]["cfi"]+c["financing"]["cff"],r["net_cash_change"])
        check(y,"cash rollforward",r["cash_beginning"]+r["net_cash_change"]+r["fx_cash_effect"],r["cash_ending"])
        check(y,"cross statement cash",r["cash_ending"],a["cash_and_equivalents"])
        if y>2016:
            check(y,"prior year cash",r["cash_beginning"],facts[(y-1,"cash_flow_statement","cash_reconciliation")]["cash_ending"])
    with engine.connect() as conn:
        assert conn.execute(text("PRAGMA integrity_check")).scalar_one() == "ok"
    return len(checked)

if __name__ == "__main__":
    from pathlib import Path
    from sqlalchemy import create_engine
    engine=create_engine("sqlite:///"+str(Path(__file__).resolve().parent/"data"/"tencent.sqlite"))
    print(f"Passed {validate(engine)} exact reconciliation checks")
    engine.dispose()
