"""Fundamental factors from annual consolidated statements via SQLAlchemy ORM.

Outputs are ratios, not percentages. Missing or zero denominators produce None.
No market prices or point-in-time backtest are included.
"""
from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.orm import Session
from models import STATEMENT_MODELS

class Margin:
    def __init__(self, session: Session, ticker: str = '300037.SZ'):
        self.session=session
        self.ticker=ticker

    def annual(self, fiscal_year: int):
        facts={}
        for model in STATEMENT_MODELS:
            rows=self.session.scalars(select(model).where(
                model.ticker==self.ticker, model.fiscal_year==fiscal_year)).all()
            if not rows:
                raise ValueError(f'No {model.__tablename__} for {self.ticker} FY{fiscal_year}')
            facts.update({row.line_item:row.value for row in rows})
        f=facts.get
        def ratio(a,b):
            return a/b if a is not None and b is not None and b!=0 else None
        def sub(a,b):
            return a-b if a is not None and b is not None else None
        revenue=f('revenue')
        gross=sub(revenue,f('cost_of_revenue'))
        fcf=sub(f('operating_cash_flow'),f('capital_expenditure'))
        return {
            'fiscal_year':fiscal_year,
            'gross_margin':ratio(gross,revenue),
            'operating_margin':ratio(f('operating_profit'),revenue),
            'net_margin':ratio(f('net_profit'),revenue),
            'parent_net_margin':ratio(f('parent_net_profit'),revenue),
            'rd_intensity':ratio(f('research_development_expenses'),revenue),
            'cfo_margin':ratio(f('operating_cash_flow'),revenue),
            'fcf_margin':ratio(fcf,revenue),
            'cash_conversion':ratio(f('operating_cash_flow'),f('net_profit')),
            'capex_intensity':ratio(f('capital_expenditure'),revenue),
            'current_ratio':ratio(f('total_current_assets'),f('total_current_liabilities')),
            'liabilities_to_assets':ratio(f('total_liabilities'),f('total_assets')),
            'free_cash_flow_cny':fcf,
            'gross_profit_cny':gross,
        }
