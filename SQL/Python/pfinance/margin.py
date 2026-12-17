"""Financial margins and selected ratios as transparent, composable factors.

All factors are ratios (0.2 = 20%) unless factor unit is 'multiple'. They are not alpha.
Banks and nonfinancial businesses use different dictionaries; gross margin/FCF margin never
apply to banks. Sign convention: cost expenses and capex use positive magnitude where marked.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Callable
import math

import pandas as pd


def is_bank(industry: str) -> bool:
    i=str(industry).lower()
    return i in {"bank", "banks", "banking", "commercial_bank", "financial_bank", "finance_bank", "银行","商业银行"} or "bank" in i or "银行" in i

@dataclass(frozen=True)
class Factor:
    name:str
    numerator:tuple[tuple[str,str], ...]
    denominator:tuple[str,str] = ("income","revenue")
    combine:str = "direct"
    sign:str = "signed"
    applies:str = "nonfinancial"
    unit:str = "ratio"
    description:str = ""
    # denominator value must be positive for ratio validity

def I(m): return ("income",m)
def C(m): return ("cashflow",m)
def B(m): return ("balance",m)

FACTORS=(
    Factor("gross_margin",(I("gross_profit"),I("revenue"),I("cost_of_revenue")),combine="gross",description="Reported gross profit or revenue minus absolute cost of revenue, / revenue"),
    Factor("operating_margin",(I("operating_profit"),),description="Operating profit / revenue"),
    Factor("pretax_margin",(I("profit_before_tax"),),description="Profit before tax / revenue"),
    Factor("net_margin",(I("net_income"),),description="Consolidated net income / revenue"),
    Factor("parent_net_margin",(I("parent_net_income"),),description="Net income attributable to parent / revenue"),
    Factor("operating_cash_flow_margin",(C("operating_cash_flow"),),description="Operating cash flow / revenue"),
    Factor("investing_cash_flow_margin",(C("investing_cash_flow"),),description="Investing cash flow / revenue (signed)"),
    Factor("financing_cash_flow_margin",(C("financing_cash_flow"),),description="Financing cash flow / revenue (signed)"),
    Factor("net_cash_change_margin",(C("net_change_cash"),),description="Reported cash and cash equivalents change / revenue (may include FX)"),
    Factor("total_cash_flow_margin",(C("operating_cash_flow"),C("investing_cash_flow"),C("financing_cash_flow")),combine="sum",description="(CFO + CFI + CFF) / revenue, excludes FX reconciliation"),
    Factor("free_cash_flow_margin",(C("operating_cash_flow"),C("capex_cash_paid")),combine="cfo_less_capex",description="(Operating cash flow − |cash capex paid|) / revenue; levered cash flow proxy"),
    Factor("capex_to_revenue",(C("capex_cash_paid"),),sign="absolute",description="Absolute cash capex paid / revenue"),
    Factor("cost_of_revenue_ratio",(I("cost_of_revenue"),),sign="absolute",description="Absolute cost of revenue / revenue"),
    Factor("selling_expense_ratio",(I("selling_expense"),),sign="absolute",description="Absolute selling expense / revenue"),
    Factor("administrative_expense_ratio",(I("administrative_expense"),),sign="absolute",description="Absolute administrative expense / revenue"),
    Factor("rd_expense_ratio",(I("research_development_expense"),),sign="absolute",description="Absolute expensed R&D / revenue (not total R&D investment)"),
    Factor("finance_expense_ratio",(I("finance_expense"),),description="Reported signed finance expense / revenue"),
    Factor("ebitda_margin",(I("ebitda"),),description="Reported EBITDA / revenue; no inferred or adjusted EBITDA used"),
    Factor("tax_expense_to_revenue",(I("income_tax_expense"),),description="Reported tax expense / revenue"),
    Factor("liabilities_to_assets",(B("total_liabilities"),),B("total_assets"),applies="both",description="Total liabilities / period-end total assets"),
    Factor("equity_to_assets",(B("total_equity"),),B("total_assets"),applies="both",description="Total equity / period-end total assets"),
    Factor("current_ratio",(B("current_assets"),),B("current_liabilities"),unit="multiple",description="Current assets / current liabilities, nonfinancial only"),
    Factor("profit_to_ending_assets",(I("net_income"),),B("total_assets"),applies="both",description="Quarter net income / ending assets; not annualized ROA"),
    Factor("profit_to_ending_equity",(I("net_income"),),B("total_equity"),applies="both",description="Quarter net income / ending equity; not annualized ROE"),
    Factor("bank_operating_profit_to_net_revenue",(I("operating_profit"),),applies="bank",description="Bank operating profit / bank operating revenue (bank-only comparator)"),
    Factor("bank_pretax_profit_to_net_revenue",(I("profit_before_tax"),),applies="bank"),
    Factor("bank_net_profit_to_net_revenue",(I("net_income"),),applies="bank"),
    Factor("bank_parent_profit_to_net_revenue",(I("parent_net_income"),),applies="bank"),
    Factor("bank_net_interest_income_share",(I("net_interest_income"),),applies="bank",description="Net interest income / net revenue; NOT bank NIM"),
    Factor("bank_net_fee_income_share",(I("net_fee_income"),),applies="bank",description="Net fee income / net revenue"),
    Factor("bank_cost_income_ratio",(I("administrative_expense"),),sign="absolute",applies="bank",description="Business and administrative expense / net revenue; excludes impairment; issuer conventions may differ"),
    Factor("bank_total_operating_expense_to_revenue",(I("operating_expense"),),sign="absolute",applies="bank",description="Reported total operating expense / net revenue (may include impairment; not cost-income ratio)"),
    Factor("bank_pre_provision_profit_to_revenue",(I("pre_provision_operating_profit"),),applies="bank",description="Reported pre-provision operating profit / net revenue"),
    Factor("bank_credit_impairment_to_revenue",(I("credit_impairment_loss"),),sign="absolute",applies="bank",description="Absolute credit impairment loss / revenue; excludes other provisions"),
    Factor("bank_cfo_to_net_revenue",(C("operating_cash_flow"),),applies="bank",description="Bank CFO / net revenue (informational only; intermediation flows distort comparisons)"),
)
FACTOR_MAP={f.name:f for f in FACTORS}

def present(r):
    return r is not None and pd.notna(r["value"]) and math.isfinite(float(r["value"]))

def _row_key(t): return t

class Margin:
    """Compute interpretable factors from FinancialDatabase.quarters() or its exported CSV.

    Missing/incompatible and not-applicable facts remain explicit status records and NaN value.
    Cross-sectional grouping separates bank from nonfinancial.
    """
    def __init__(self, quarter_facts:pd.DataFrame):
        required={"ticker","company","industry","period_end","statement","metric","value","currency","unit"}
        missing=required-set(quarter_facts.columns)
        if missing: raise ValueError(f"missing columns {missing}")
        self.data=quarter_facts.copy()
        if self.data.duplicated(["ticker","period_end","statement","metric"]).any():
            raise ValueError("quarter facts must be uniquely resolved before factor calculation")

    @staticmethod
    def catalog() -> pd.DataFrame:
        return pd.DataFrame([{"factor":f.name,"applies":f.applies,"description":f.description,
                              "unit":f.unit,"numerator":str(f.numerator),"denominator":str(f.denominator),
                              "combine":f.combine,"sign":f.sign} for f in FACTORS])

    @staticmethod
    def safe_divide(numerator, denominator):
        if numerator is None or denominator is None or pd.isna(numerator) or pd.isna(denominator): return None,"missing_input"
        n,d=float(numerator),float(denominator)
        if not (math.isfinite(n) and math.isfinite(d)): return None,"nonfinite_input"
        if d<=0: return None,"nonpositive_denominator"
        return n/d,"ok"

    def compute(self, names:list[str]|None=None, *, include_not_applicable:bool=False) -> pd.DataFrame:
        chosen=FACTORS if names is None else [FACTOR_MAP[n] for n in names]
        result=[]
        for (ticker,period),g in self.data.groupby(["ticker","period_end"],sort=True):
            company,industry=g.iloc[0][["company","industry"]]
            family="bank" if is_bank(industry) else "nonfinancial"
            index={(r["statement"],r["metric"]):r for r in g.to_dict("records")}
            for f in chosen:
                record={"ticker":ticker,"company":company,"industry":industry,"comparison_group":family,
                        "period_end":period,"factor":f.name,"factor_unit":f.unit,"value":None,
                        "numerator_value":None,"denominator_value":None,"currency":"",
                        "status":"","disclosed_on":"","point_in_time_ready":False,"sources":"","scope":""}
                if f.applies not in ("both",family):
                    if include_not_applicable:
                        record["status"]="not_applicable"; result.append(record)
                    continue
                den=index.get(f.denominator)
                nums=[index.get(k) for k in f.numerator]
                if f.combine=="gross":
                    if present(nums[0]): nums=nums[:1]
                    else: nums=nums[1:]
                used=[*nums,den]
                existing=[r for r in used if r is not None]
                record["scope"]=" | ".join(sorted({x.get("scope","unknown") for x in existing}))
                record["sources"]=" | ".join(dict.fromkeys(y.get("source_url","") for y in existing if y.get("source_url","")))
                disclosed=[y.get("disclosed_on","") for y in existing]
                if existing and len(existing)==len(used) and all(pd.notna(d) and str(d).strip() for d in disclosed):
                    record["disclosed_on"]=max(disclosed); record["point_in_time_ready"]=True
                if any(not present(r) for r in used):
                    missing=[k[1] for k in [*f.numerator,f.denominator] if not present(index.get(k))]
                    record["status"]="missing_input:"+",".join(missing);result.append(record);continue
                if len({r.get("scope","unknown") for r in used})!=1:
                    record["status"]="incompatible_reporting_scope";result.append(record);continue
                if any(r["unit"]!="base" for r in used) or len({r["currency"] for r in used})!=1:
                    record["status"]="incompatible_currency_or_unit";result.append(record);continue
                amounts=[float(r["value"]) for r in nums]
                if f.combine=="gross" and len(nums)==2: n=amounts[0]-abs(amounts[1])
                elif f.combine=="cfo_less_capex": n=amounts[0]-abs(amounts[1])
                elif f.combine=="sum": n=sum(amounts)
                else: n=amounts[0]
                if f.sign=="absolute": n=abs(n)
                d=float(den["value"])
                val,stat=self.safe_divide(n,d)
                record.update(value=val,status=stat,numerator_value=n,denominator_value=d,currency=den["currency"])
                result.append(record)
        return pd.DataFrame(result,columns=["ticker","company","industry","comparison_group","period_end","factor","factor_unit","value","numerator_value","denominator_value","currency","status","disclosed_on","point_in_time_ready","sources","scope"])

    # Typical script entrypoints encapsulate the same validation / comparability rules.
    def gross_margin(self): return self.compute(["gross_margin"])
    def operating_margin(self): return self.compute(["operating_margin"])
    def net_margin(self): return self.compute(["net_margin"])
    def cash_flow_margin(self): return self.compute(["operating_cash_flow_margin"])
    def free_cash_flow_margin(self): return self.compute(["free_cash_flow_margin"])
