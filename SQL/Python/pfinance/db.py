"""Financial fact store. Raw cumulative flows are NEVER mistaken for quarter flows."""
from __future__ import annotations

import csv
import gzip
import json
import math
import re
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path
from typing import Iterable

import pandas as pd
from sqlalchemy import (
    Column, Float, Index, Integer, MetaData, String, Table,
    UniqueConstraint, create_engine, delete, insert, select
)

metadata = MetaData()
facts = Table(
    "financial_facts", metadata,
    Column("id", Integer, primary_key=True),
    Column("ticker", String, nullable=False),
    Column("company", String, nullable=False),
    Column("industry", String, nullable=False),
    Column("period_end", String(10), nullable=False),
    Column("statement", String, nullable=False),
    Column("metric", String, nullable=False),
    Column("value", Float, nullable=True),  # as reported, no implicit zero
    Column("currency", String, nullable=False),
    Column("unit", String, nullable=False),
    Column("period_type", String, nullable=False),
    Column("source_url", String, nullable=False),
    Column("disclosed_on", String, nullable=False, default=""),
    Column("source_update_on", String, nullable=False, default=""),
    Column("available_on", String, nullable=False, default=""),
    Column("raw_metric", String, nullable=False, default=""),
    Column("scope", String, nullable=False, default=""),
    Column("source_record_json", String, nullable=False, default=""),
    UniqueConstraint("ticker", "period_end", "statement", "metric", "period_type", "available_on",
                     name="uq_fact_vintage"),
)
Index("idx_facts_period", facts.c.ticker, facts.c.period_end)
Index("idx_facts_disclosure", facts.c.available_on)

quarter_facts = Table(
    "quarter_facts", metadata,
    Column("id", Integer, primary_key=True),
    Column("ticker", String, nullable=False),
    Column("company", String, nullable=False),
    Column("industry", String, nullable=False),
    Column("period_end", String(10), nullable=False),
    Column("statement", String, nullable=False),
    Column("metric", String, nullable=False),
    Column("value", Float, nullable=True),  # normalized base currency
    Column("currency", String, nullable=False),
    Column("unit", String, nullable=False),
    Column("state", String, nullable=False),
    Column("derived_from", String, nullable=False),
    Column("scope", String, nullable=False),
    Column("source_url", String, nullable=False),
    Column("disclosed_on", String, nullable=False),
    UniqueConstraint("ticker", "period_end", "statement", "metric",
                     name="uq_quarter_fact"),
)
Index("idx_q_point", quarter_facts.c.ticker, quarter_facts.c.period_end)

METRIC_ALIASES = {
    "sales": "revenue", "total_revenue": "revenue", "operating_revenue": "revenue",
    "营业收入": "revenue", "营业总收入":"revenue", "收入":"revenue",
    "营业成本":"cost_of_revenue", "销售成本":"cost_of_revenue", "cost_of_goods_sold":"cost_of_revenue",
    "cost_of_sales": "cost_of_revenue", "cogs":"cost_of_revenue",
    "毛利":"gross_profit", "gross_income":"gross_profit",
    "营业利润":"operating_profit", "operating_income":"operating_profit",
    "利润总额":"profit_before_tax", "pretax_income":"profit_before_tax", "profit_before_income_tax":"profit_before_tax",
    "净利润":"net_income", "net_profit":"net_income", "profit_for_the_period":"net_income",
    "归属于母公司所有者的净利润":"parent_net_income", "归属于母公司股东的净利润":"parent_net_income",
    "net_income_attributable_to_parent":"parent_net_income", "profit_attributable_to_owners":"parent_net_income",
    "所得税费用":"income_tax_expense", "tax_expense":"income_tax_expense",
    "经营活动产生的现金流量净额":"operating_cash_flow", "cash_flow_from_operations":"operating_cash_flow", "cfo":"operating_cash_flow",
    "投资活动产生的现金流量净额":"investing_cash_flow", "cash_flow_from_investing":"investing_cash_flow", "cfi":"investing_cash_flow",
    "筹资活动产生的现金流量净额":"financing_cash_flow", "cash_flow_from_financing":"financing_cash_flow", "cff":"financing_cash_flow",
    "现金及现金等价物净增加额":"net_change_cash", "net_increase_in_cash":"net_change_cash", "change_in_cash":"net_change_cash",
    "购建固定资产、无形资产和其他长期资产支付的现金":"capex_cash_paid",
    "capital_expenditure":"capex_cash_paid", "capital_expenditures":"capex_cash_paid", "capex":"capex_cash_paid",
    "资产总计":"total_assets", "负债合计":"total_liabilities", "所有者权益合计":"total_equity", "股东权益合计":"total_equity",
    "利息净收入":"net_interest_income", "手续费及佣金净收入":"net_fee_income",
    "手续费及佣金净收入(净额)":"net_fee_income", "net_fee_and_commission_income":"net_fee_income",
    "利息收入":"interest_income","利息支出":"interest_expense",
    "业务及管理费":"operating_expense", "经营费用":"operating_expense", "operating_expenses":"operating_expense",
    "信用减值损失":"credit_impairment_loss", "资产减值损失":"asset_impairment_loss",
    "销售费用":"selling_expense", "营销费用":"selling_expense", "管理费用":"administrative_expense",
    "研发费用":"research_development_expense", "r&d_expense":"research_development_expense",
    "财务费用":"finance_expense",
}

SCALE = {
    "1":1, "base":1, "yuan":1, "元":1, "cny":1, "rmb":1, "hkd":1, "usd":1,
    "thousand":1000, "thousands":1000, "k":1000, "千元":1000, "千":1000,
    "wan":10000, "万元":10000, "万":10000, "10k":10000,
    "million":1000000, "millions":1000000, "m":1000000, "mn":1000000, "百万元":1000000,
    "billion":1000000000, "billions":1000000000, "bn":1000000000, "亿元":100000000, "亿":100000000,
}
NONMONETARY = {
    "%":"percent","percent":"percent","percentage":"percent","ratio":"ratio","times":"ratio",
    "shares":"shares","share":"shares","per_share":"per_share","cny/share":"per_share",
    "rmb/share":"per_share", "元/股":"per_share", "元/每股":"per_share","hkd/share":"per_share",
    "days":"days","count":"count",
}
FIELD_ALIASES = {
    "ticker":["ticker","symbol","stock_code","company_ticker"],
    "company":["company","company_name","issuer","name"],
    "industry":["industry","sector","company_type"],
    "period_end":["period_end","report_date","report_period","reporting_date","fiscal_period_end","date"],
    "statement":["statement","statement_type","financial_statement","table"],
    "metric":["metric","line_item","canonical_metric","item","field"],
    "value":["value","amount","reported_value"],
    "currency":["currency"],
    "unit":["unit","value_unit","scale"],
    "period_type":["period_type","period_basis","basis","period_kind"],
    "source_url":["source_url","source","url"],
    "disclosed_on":["disclosed_on","filing_date","disclosure_date","announcement_date","publication_date","notice_date"],
    "source_update_on":["source_update_on","updated_on","update_date","data_update_date"],
    "raw_metric":["raw_metric","original_metric","line_item_name","label","source_field","source_label"],
    "scope":["scope","report_scope","statement_scope"]
}
STATEMENTS = {
    "income":"income", "income_statement":"income", "profit_loss":"income", "profit":"income", "is":"income", "profit_and_loss":"income", "利润表":"income",
    "balance":"balance","balance_sheet":"balance","balancesheet":"balance","bs":"balance","资产负债表":"balance",
    "cashflow":"cashflow","cash_flow":"cashflow","cash_flow_statement":"cashflow","cashflow_statement":"cashflow","cf":"cashflow","现金流量表":"cashflow",
}
PERIOD_TYPES = {
    "quarter":"quarter","quarterly":"quarter","discrete":"quarter","quarter_only":"quarter","single_quarter":"quarter","quarter_flow":"quarter","discrete_quarter":"quarter","q":"quarter",
    "ytd":"ytd","year_to_date":"ytd","cumulative":"ytd","cumulative_ytd":"ytd","cum":"ytd",
    "annual":"annual","year":"annual","fy":"annual","full_year":"annual",
    "instant":"instant","point_in_time":"instant","stock":"instant","as_of":"instant","snapshot":"instant"
}

def key(s: str) -> str:
    return re.sub(r"\s+", "_", str(s).strip().lower().replace("-", "_"))

def iso(value: str | date, optional: bool=False) -> str:
    if value is None or str(value).strip() in ("", "None", "nan"):
        if optional:
            return ""
        raise ValueError("required date missing")
    return date.fromisoformat(str(value).strip()[:10]).isoformat()

def normalized_metric(metric: str) -> str:
    k = key(metric)
    return METRIC_ALIASES.get(k, k)

def number(v) -> float|None:
    if v is None or str(v).strip() in ("","--","-","—","N/A","NA","None","nan"):
        return None
    s = str(v).strip().replace(",","").replace("，","")
    if s.startswith("(") and s.endswith(")"):
        s = "-" + s[1:-1]
    n = float(s)
    if not math.isfinite(n):
        raise ValueError("nonfinite fact value")
    return n

def get_scale(unit: str) -> tuple[float,str]:
    u = str(unit).strip().lower()
    if u in NONMONETARY: return 1, NONMONETARY[u]
    if u in SCALE: return SCALE[u], "base"
    u = re.sub(r"^(rmb|cny|hkd|usd|人民币)\s*[-_ ]?\s*", "", u)
    if u in SCALE: return SCALE[u], "base"
    raise ValueError(f"unsupported unit {unit!r}; use explicit scale or nonmonetary unit")

def quarter_idx(end:str) -> int:
    day = date.fromisoformat(end)
    ends = {(3,31):1,(6,30):2,(9,30):3,(12,31):4}
    if (day.month, day.day) not in ends:
        raise ValueError(f"{end}: not a calendar-quarter end; fiscal calendars other than Dec year-end unsupported")
    return ends[(day.month,day.day)]

def normalized_row(row: dict) -> dict:
    lowered = {key(k): v for k,v in row.items()}
    out = {}
    for target, aliases in FIELD_ALIASES.items():
        out[target] = next((lowered[a] for a in aliases if a in lowered and lowered[a] is not None), "")
    for field in ("ticker","company","industry","period_end","statement","metric","currency","unit","period_type","source_url"):
        if not str(out[field]).strip():
            raise ValueError(f"missing {field}")
    out.update(ticker=str(out["ticker"]).strip(), company=str(out["company"]).strip(),
               industry=key(out["industry"]), period_end=iso(out["period_end"]),
               currency=str(out["currency"]).strip().upper().replace("RMB","CNY"),
               unit=str(out["unit"]).strip(), value=number(out["value"]),
               disclosed_on=iso(out["disclosed_on"], optional=True),
               source_update_on=iso(out["source_update_on"], optional=True),
               source_url=str(out["source_url"]).strip(),
               raw_metric=str(out["raw_metric"] or out["metric"]).strip(),
               scope=key(out["scope"]) if out["scope"] else "unknown",
               source_record_json=json.dumps(row,ensure_ascii=False,sort_keys=True,default=str))
    quarter = quarter_idx(out["period_end"])
    if out["disclosed_on"] and out["disclosed_on"] < out["period_end"]:
        raise ValueError("disclosed_on precedes period end")
    # Later provider update may include a revision. Never treat it as known on the earlier notice date.
    # Unknown disclosure date stays unavailable for an as_of filter, even if source update exists.
    out["available_on"] = max(out["disclosed_on"], out["source_update_on"]) if out["disclosed_on"] else ""
    out["statement"] = STATEMENTS[key(out["statement"])]
    out["period_type"] = PERIOD_TYPES[key(out["period_type"])]
    out["metric"] = normalized_metric(out["metric"])
    _, unit_type = get_scale(out["unit"])
    # Non-additive flow metrics (EPS, per-share, ratios) may be stored but cannot be differenced.
    if out["statement"] == "balance" and out["period_type"] != "instant":
        raise ValueError("balance statement must be instant")
    if out["statement"] != "balance" and out["period_type"] == "instant" and unit_type=="base":
        # Cash balance end/begin are snapshot metrics and may legitimately be instantaneous.
        pass
    if out["period_type"]=="annual" and quarter!=4:
        raise ValueError("annual flow must end on Dec 31")
    return out

def _raw_key(r):
    return tuple(r[k] for k in ("ticker","period_end","statement","metric","period_type","available_on"))

def _same(a,b):
    return all(a[k]==b[k] for k in ("value","currency","unit","company","industry","scope"))

class FinancialDatabase:
    def __init__(self, path: str|Path=":memory:"):
        path = str(path)
        if path != ":memory:": Path(path).parent.mkdir(parents=True,exist_ok=True)
        self.engine = create_engine("sqlite:///:memory:" if path == ":memory:" else f"sqlite:///{Path(path).resolve()}")
        metadata.create_all(self.engine)

    def ingest_rows(self, rows: Iterable[dict], *, refresh:bool=True) -> dict:
        """Strict validation; same vintage with conflicting amounts is an error, not overwrite.
        Identical rows deduplicate, keeping the first source. A later disclosure is a separate vintage.
        """
        prepared={}
        skipped=0
        for i,row in enumerate(rows,1):
            try:
                r=normalized_row(row)
            except (ValueError, KeyError) as e:
                raise ValueError(f"row {i}: {e}") from e
            k=_raw_key(r)
            if k in prepared:
                if _same(prepared[k],r): skipped+=1; continue
                raise ValueError(f"conflicting input vintage {k}")
            prepared[k]=r
        inserted=0
        with self.engine.begin() as conn:
            existing={_raw_key(r):dict(r) for r in conn.execute(select(facts)).mappings()}
            new=[]
            for k,r in prepared.items():
                if k in existing:
                    if not _same(existing[k],r):
                        raise ValueError(f"conflicting stored vintage {k}; resolve source explicitly")
                    skipped+=1
                else:
                    new.append(r)
            if new: conn.execute(insert(facts),new)
            inserted=len(new)
        if refresh: self.refresh_quarters()
        return {"inserted":inserted,"duplicates":skipped}

    def ingest_csv(self, path: str|Path, *, refresh:bool=True) -> dict:
        opener=gzip.open if str(path).endswith(".gz") else open
        with opener(path,"rt",encoding="utf-8-sig",newline="") as f:
            return self.ingest_rows(csv.DictReader(f), refresh=refresh)

    def raw(self, as_of:str|None=None) -> pd.DataFrame:
        q=select(facts)
        if as_of:
            cutoff=iso(as_of)
            q=q.where(facts.c.available_on!="", facts.c.available_on<=cutoff)
        with self.engine.connect() as conn:
            return pd.read_sql(q,conn)

    def quarters(self, *, as_of:str|None=None) -> pd.DataFrame:
        """Canonical single-quarter flows or point-in-time snapshots.

        All source dates must be known and no later than as_of for historical queries. Unknown
        disclosure dates are allowed for retrospective descriptive analysis only. Missing prior
        YTD data makes later cumulative period null rather than inventing a quarter.
        """
        raw=self.raw(as_of)
        records=raw.to_dict("records")
        latest={}
        for r in records:
            k=tuple(r[f] for f in ("ticker","period_end","statement","metric","period_type"))
            if k not in latest or r["available_on"]>latest[k]["available_on"]: latest[k]=r
        groups=defaultdict(dict)
        for r in latest.values():
            group=(r["ticker"],r["period_end"][:4],r["statement"],r["metric"])
            groups[group][(quarter_idx(r["period_end"]),r["period_type"])]=r
        out=[]
        def base(row):
            scale,u=get_scale(row["unit"])
            value=row["value"]
            return (None if value is None or pd.isna(value) else float(value)*scale),u
        for group,rows in groups.items():
            for q in sorted({k[0] for k in rows}):
                direct=rows.get((q,"quarter")); instant=rows.get((q,"instant"))
                ytd=rows.get((q,"ytd")); annual=rows.get((q,"annual"))
                cumulative=max([v for v in (annual,ytd) if v is not None],key=lambda x:x["available_on"],default=None)
                r=instant or direct or cumulative
                if r is None: continue
                value,unit=base(r)
                state="snapshot" if instant else "reported_quarter" if direct else "derived_q1"
                used=[r]
                if direct and cumulative and cumulative["available_on"]>direct["available_on"]:
                    # Prefer a newer cumulative vintage to stale discrete values, hence a fresh derivation.
                    r=cumulative; direct=None; value,unit=base(r); state="derived_q1"; used=[r]
                if not instant and not direct and q>1:
                    # Prefer the preceding reported YTD. If absent, use an earlier
                    # cumulative figure plus every intervening reported discrete quarter.
                    # Never fill a missing quarter or divide an annual flow by four.
                    previous=[]
                    for anchor in range(q-1,-1,-1):
                        cumulative_prev=rows.get((anchor,"ytd")) if anchor else None
                        if anchor and cumulative_prev is None: continue
                        candidate=([cumulative_prev] if anchor else []) + [
                            rows.get((i,"quarter")) for i in range(anchor+1,q)]
                        if candidate and all(x is not None for x in candidate):
                            previous=candidate
                            break
                    if unit!="base" or r["metric"] in {"eps","basic_eps","diluted_eps","earnings_per_share"}:
                        value=None; state="non_additive_ytd"
                    elif not previous:
                        value=None; state="missing_prior_ytd"
                    else:
                        prior_values=[base(x) for x in previous]
                        used.extend(previous)
                        if value is None or any(v is None for v,u in prior_values):
                            value=None; state="missing_reported_value"
                        elif any(x["scope"]!=r["scope"] for x in previous):
                            value=None; state="incompatible_prior_scope"
                        elif any(x["currency"]!=r["currency"] or u!=unit for x,(v,u) in zip(previous,prior_values)):
                            value=None; state="incompatible_prior_unit"
                        else:
                            value-=sum(v for v,u in prior_values)
                            state="derived_ytd_difference" if len(previous)==1 and previous[0]["period_type"]=="ytd" else "derived_cumulative_less_reported_quarters"
                if value is None and state in {"snapshot","reported_quarter","derived_q1"}:
                    state="missing_reported_value"
                observed_dates=[x["available_on"] for x in used]
                available_on=max(observed_dates) if all(observed_dates) else ""
                out.append({k:r[k] for k in ("ticker","company","industry","period_end","statement","metric","currency","scope")} |
                           {"value":value,"unit":unit,"state":state,"derived_from":" | ".join(x["period_end"]+":"+x["period_type"] for x in used),
                            "source_url":" | ".join(dict.fromkeys(x["source_url"] for x in used)),
                            "disclosed_on":available_on})
        cols=[c.name for c in quarter_facts.columns if c.name!="id"]
        return pd.DataFrame(out,columns=cols).sort_values(["ticker","period_end","statement","metric"]).reset_index(drop=True)

    def refresh_quarters(self) -> int:
        df=self.quarters()
        rows=df.astype(object).where(pd.notna(df),None).to_dict("records")
        with self.engine.begin() as conn:
            conn.execute(delete(quarter_facts))
            if rows: conn.execute(insert(quarter_facts), rows)
        return len(rows)

    def sql(self, query:str, params:dict|None=None) -> pd.DataFrame:
        """Read-only SQL via pandas. SQLite read-only guard prevents accidental mutation."""
        from sqlalchemy import text
        first=query.lstrip().lower()
        if not first.startswith(("select","with","pragma","--","/*")):
            raise ValueError("only read-only SELECT/CTE/inspection SQL is supported")
        with self.engine.connect() as conn:
            conn.exec_driver_sql("PRAGMA query_only=ON")
            try: return pd.read_sql(text(query),conn,params=params or {})
            finally: conn.exec_driver_sql("PRAGMA query_only=OFF")

    def export_quarters(self,path:str|Path,*,as_of:str|None=None):
        p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
        self.quarters(as_of=as_of).to_csv(p,index=False)
