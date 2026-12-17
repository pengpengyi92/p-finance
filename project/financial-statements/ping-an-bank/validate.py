"""Exact financial identity checks for Ping An Bank's three statements."""
from collections import defaultdict
from sqlalchemy import select, text
from sqlalchemy.orm import Session
from models import STATEMENT_MODELS

def validate(engine):
    facts = defaultdict(dict)
    years = defaultdict(set)
    with Session(engine) as session:
        for model in STATEMENT_MODELS:
            for row in session.scalars(select(model)):
                assert row.source_url.startswith("https://static.cninfo.com.cn/") and "#page=" in row.source_url, row.source_url
                assert row.ticker == "000001.SZ"
                assert row.report_year in (2017,2019,2021,2023,2025)
                assert row.report_year - row.fiscal_year in (0,1)
                assert row.unit in ("CNY_million","CNY_per_share"), row.unit
                if row.unit=="CNY_million":
                    assert row.value == row.value.to_integral_value()
                group=facts[(row.fiscal_year,model.__tablename__,row.section)]
                assert row.line_item not in group, f"Ambiguous selected vintage: {row.fiscal_year} {model.__tablename__} {row.line_item}"
                group[row.line_item]=row.value
                years[model.__tablename__].add(row.fiscal_year)
    assert len(years)==3
    for ys in years.values(): assert ys==set(range(2016,2026))
    checks=[]
    def check(y,label,lhs,rhs):
        assert lhs==rhs,f"{y} {label}: {lhs} != {rhs}"
        checks.append((y,label))
    for y in range(2016,2026):
        def g(t,s): return facts[(y,t,s)]
        i=g("income_statement","income")
        def isum(*keys): return sum(i.get(key,0) for key in keys)
        check(y,"net interest income",isum("interest_income","interest_expense"),i["net_interest_income"])
        check(y,"net fees and commissions",isum("fee_commission_income","fee_commission_expense"),i["net_fee_commission_income"])
        check(y,"operating revenue components",isum("net_interest_income","net_fee_commission_income","investment_income","fair_value_gain_loss","fx_gain_loss","other_operating_income","asset_disposal_gain_loss","other_income"),i["revenue"])
        check(y,"operating expenses",isum("taxes_surcharges","business_admin_expense"),i["operating_expense"])
        check(y,"pre impairment operating profit",isum("revenue","operating_expense"),i["pre_impairment_operating_profit"])
        check(y,"operating profit",isum("pre_impairment_operating_profit","asset_impairment_loss","credit_impairment_loss","other_asset_impairment_loss"),i["operating_profit"])
        check(y,"profit before tax",isum("operating_profit","nonoperating_income","nonoperating_expense"),i["profit_before_tax"])
        check(y,"net profit",isum("profit_before_tax","income_tax_expense"),i["net_profit"])
        if "continuing_operations_net_profit" in i:
            check(y,"operations profit",isum("continuing_operations_net_profit","discontinued_operations_net_profit"),i["net_profit"])
        if "parent_net_profit" in i:
            check(y,"attributable net profit",i["parent_net_profit"],i["net_profit"])
        oci_components=[k for k in i if k.startswith("oci_") and k not in ("oci_reclassifiable_total","oci_equity_investment_fair_value_change")]
        check(y,"reclassifiable OCI",sum(i[k] for k in oci_components),i["oci_reclassifiable_total"])
        if "other_comprehensive_income" in i:
            check(y,"other comprehensive income",isum("oci_reclassifiable_total","oci_equity_investment_fair_value_change"),i["other_comprehensive_income"])
            check(y,"total comprehensive income",isum("net_profit","other_comprehensive_income"),i["total_comprehensive_income"])
        else:
            check(y,"total comprehensive income",isum("net_profit","oci_reclassifiable_total"),i["total_comprehensive_income"])
        b={s:g("balance_sheet",s) for s in ("assets","liabilities","equity","equity_detail")}
        for s,total in (("assets","total_assets"),("liabilities","total_liabilities"),("equity","total_equity")):
            check(y,s,sum(v for k,v in b[s].items() if not k.startswith("total_")),b[s][total])
        if b["equity_detail"]:
            check(y,"other equity instruments detail",sum(b["equity_detail"].values()),b["equity"]["other_equity_instruments"])
        check(y,"accounting equation",b["liabilities"]["total_liabilities"]+b["equity"]["total_equity"],b["assets"]["total_assets"])
        check(y,"reported balance",b["equity"]["total_liabilities_and_equity"],b["assets"]["total_assets"])
        c={s:g("cash_flow_statement",s) for s in ("operating","investing","financing","cash_reconciliation")}
        for s,k in (("operating","cfo"),("investing","cfi"),("financing","cff")):
            section=c[s]
            inflow=s+"_cash_inflows";outflow=s+"_cash_outflows"
            # Signed inflow/outflow detail sums exclude subtotals.
            details={key:value for key,value in section.items() if key not in (k,inflow,outflow)}
            check(y,inflow,sum(v for v in details.values() if v>0),section[inflow])
            check(y,outflow,sum(v for v in details.values() if v<0),section[outflow])
            check(y,k,section[inflow]+section[outflow],section[k])
        r=c["cash_reconciliation"]
        check(y,"cash change inclusive of FX",c["operating"]["cfo"]+c["investing"]["cfi"]+c["financing"]["cff"]+r["fx_cash_effect"],r["net_cash_change"])
        check(y,"cash roll-forward",r["cash_beginning"]+r["net_cash_change"],r["cash_ending"])
        # Cash equivalents not the same as central-bank cash line on a bank balance sheet.
        # Check numerical continuity (including FY2020); this does not establish comparable economic scope.
        if y > 2016:
            check(y,"prior closing cash",r["cash_beginning"],facts[(y-1,"cash_flow_statement","cash_reconciliation")]["cash_ending"])
    with engine.connect() as conn:
        assert conn.execute(text("PRAGMA integrity_check")).scalar_one()=="ok"
    return len(checks)

if __name__=="__main__":
    from pathlib import Path
    from sqlalchemy import create_engine
    engine = create_engine("sqlite:///"+str(Path(__file__).resolve().parent/"data"/"ping_an_bank.sqlite"))
    try:
        print(f"Passed {validate(engine)} exact reconciliation checks")
    finally:
        engine.dispose()
