"""Quarterly descriptive research: TS, XS ranks, revenue growth and plots."""
from __future__ import annotations
from pathlib import Path

import pandas as pd
from .margin import is_bank


def time_series(factors:pd.DataFrame, ticker:str, factor:str) -> pd.DataFrame:
    d=factors.loc[(factors.ticker==ticker)&(factors.factor==factor)].copy()
    return d.sort_values("period_end").reset_index(drop=True)


def cross_section(factors:pd.DataFrame, period_end:str, factor:str, *, comparison_group:str|None=None) -> pd.DataFrame:
    """Returns every available entity in an exact quarter, never substitutes a prior quarter."""
    d=factors.loc[(factors.period_end==period_end)&(factors.factor==factor)].copy()
    if comparison_group: d=d[d.comparison_group==comparison_group]
    return d.sort_values(["comparison_group","ticker"]).reset_index(drop=True)


def rank_factors(factors:pd.DataFrame, *, ascending:bool=False, min_members:int=2,
                 by_industry:bool=False) -> pd.DataFrame:
    """Ranks only valid observations within period/factor/bank-or-nonfinancial family.

    Values are mechanical ranks, not a prediction. Some factors need ascending=True (e.g., costs).
    Ties receive average ranks; a singleton is explicitly NOT ranked. Optional narrower industry
    grouping is useful as the universe grows.
    """
    if min_members<2: raise ValueError("ranking needs at least two peers")
    out=factors.copy()
    out["rank"]=float("nan");out["percentile"]=float("nan")
    out["eligible_count"]=0;out["rank_status"]="not_eligible"
    cols=["period_end","factor","comparison_group"] + (["industry"] if by_industry else [])
    for _,g in out.groupby(cols,sort=True):
        if g.iloc[0].factor in {"finance_expense_ratio","tax_expense_to_revenue"}:
            out.loc[g.index,"rank_status"]="signed_expense_convention_not_harmonized"
            continue
        valid=g.loc[(g.status=="ok") & g.value.notna()]
        out.loc[g.index,"eligible_count"]=len(valid)
        if len(valid)<min_members:
            out.loc[valid.index,"rank_status"]="insufficient_peers"
            continue
        rank=valid.value.rank(method="average",ascending=ascending)
        out.loc[rank.index,"rank"]=rank
        out.loc[rank.index,"percentile"]=1-(rank-1)/(len(valid)-1)
        out.loc[rank.index,"rank_status"]="ok"
    return out


def revenue_growth(quarter_facts:pd.DataFrame) -> pd.DataFrame:
    """Revenue QoQ and YoY from exact prior quarters; no forward fill or mixed currency."""
    d=quarter_facts.loc[(quarter_facts.statement=="income")&(quarter_facts.metric=="revenue")].copy()
    observations=[]
    for tick,g in d.groupby("ticker"):
        rows={pd.Period(r["period_end"],freq="Q-DEC"):r for r in g.to_dict("records")}
        for period,r in sorted(rows.items()):
            for suffix,lag in (("qoq",1),("yoy",4)):
                old=rows.get(period-lag)
                status="ok";val=None
                if old is None or pd.isna(r["value"]) or pd.isna(old["value"]):status="missing_prior_or_current"
                elif old.get("scope","unknown")!=r.get("scope","unknown"):status="incompatible_reporting_scope"
                elif old["currency"]!=r["currency"] or old["unit"]!=r["unit"]:status="incompatible_currency_or_unit"
                elif old["value"]<=0:status="nonpositive_prior_revenue"
                else:val=r["value"]/old["value"]-1
                ds=[r.get("disclosed_on",""), old.get("disclosed_on","") if old else ""]
                observations.append({"ticker":tick,"company":r["company"],"industry":r["industry"],
                                     "comparison_group":"bank" if is_bank(r["industry"]) else "nonfinancial",
                                     "period_end":r["period_end"],"factor":"revenue_growth_"+suffix,
                                     "factor_unit":"ratio","value":val,"status":status,
                                     "disclosed_on":max(ds) if all(pd.notna(x) and str(x).strip() for x in ds) else "",
                                     "point_in_time_ready":all(pd.notna(x) and str(x).strip() for x in ds),
                                     "numerator_value":r["value"],"denominator_value":old["value"] if old else None,
                                     "currency":r["currency"],"sources":" | ".join(dict.fromkeys(x.get("source_url","") for x in [r,old] if x is not None))})
    return pd.DataFrame(observations,columns=["ticker","company","industry","comparison_group","period_end","factor","factor_unit","value","status","disclosed_on","point_in_time_ready","numerator_value","denominator_value","currency","sources"])


def plot_series(factors:pd.DataFrame, factor:str, output_path:str|Path, *, tickers:list[str]|None=None,
                comparison_group:str|None=None) -> Path:
    """Save line chart with missing observations left as gaps and no cross-family conflation."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.ticker as mtick
    x=factors.loc[factors.factor==factor].copy()
    if tickers: x=x[x.ticker.isin(tickers)]
    if comparison_group: x=x[x.comparison_group==comparison_group]
    if x.empty: raise ValueError("no observations for this factor")
    groups=sorted(x.comparison_group.unique())
    if len(groups)>1:
        raise ValueError("specify comparison_group: bank/nonfinancial; avoid unlike peer charts")
    # Reindex to full calendar quarters so unavailable periods appear as breaks.
    dates=pd.period_range(pd.Period(x.period_end.min(),freq="Q-DEC"),pd.Period(x.period_end.max(),freq="Q-DEC"),freq="Q-DEC")
    fig,ax=plt.subplots(figsize=(12,6),layout="constrained")
    for ticker,g in x.groupby("ticker"):
        s=g.copy(); s["fiscal_quarter"]=pd.PeriodIndex(s.period_end,freq="Q-DEC")
        s.loc[s.status!="ok","value"]=float("nan")
        vals=s.set_index("fiscal_quarter").value.reindex(dates)
        ax.plot(dates.to_timestamp(how="end"),vals,label=f"{ticker} · {g.iloc[0].company}",marker="o",linewidth=1.6,markersize=3)
    if (x.factor_unit=="ratio").all(): ax.yaxis.set_major_formatter(mtick.PercentFormatter(xmax=1))
    ax.set_title(f"{factor.replace('_',' ').title()} | {groups[0]} (quarterly)")
    ax.set_xlabel("Fiscal quarter ending")
    ax.set_ylabel("Percent" if (x.factor_unit=="ratio").all() else "Multiple")
    ax.grid(alpha=.24); ax.legend(loc="best"); ax.axhline(0,color="#64748b",linewidth=.6)
    path=Path(output_path);path.parent.mkdir(parents=True,exist_ok=True);fig.savefig(path,dpi=150);plt.close(fig)
    return path
