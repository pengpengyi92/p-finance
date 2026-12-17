"""Exact cent-level reconciliations on the SQLite ORM facts; missing required facts fail."""
from decimal import Decimal
from collections import defaultdict
from sqlalchemy import select
from sqlalchemy.orm import Session
from models import STATEMENT_MODELS, BalanceSheet, IncomeStatement, CashFlowStatement
YEARS=range(2016,2026)

def validate(engine):
    count=0
    with Session(engine) as session:
        for year in YEARS:
            d={}
            for cls in STATEMENT_MODELS:
                facts=session.scalars(select(cls).where(cls.fiscal_year==year)).all()
                assert facts and all(f.ticker=='300037.SZ' and f.report_year==year+(year%2==0) for f in facts)
                d[cls]={f.line_item: f.value for f in facts}
                assert len(d[cls])==len(facts)
            b,i,c=(d[k] for k in (BalanceSheet,IncomeStatement,CashFlowStatement))
            z=Decimal(0)
            def eq(label,actual,expected):
                nonlocal count
                assert actual==expected, f'{year} {label}: {actual} != {expected}, delta {actual-expected}'
                count+=1
            def subtotal(record, total, items, subtract=()):
                eq(total,record[total],sum((record.get(x,z) for x in items),z)-sum((record.get(x,z) for x in subtract),z))
            subtotal(b,'total_current_assets','cash_and_bank financial_assets_fvtpl_legacy trading_financial_assets derivative_financial_assets notes_receivable accounts_receivable receivables_financing prepayments interest_receivable other_receivables inventories noncurrent_assets_due_within_one_year other_current_assets'.split())
            subtotal(b,'total_noncurrent_assets','available_for_sale_financial_assets long_term_equity_investments other_equity_investments investment_property property_plant_equipment construction_in_progress construction_materials right_of_use_assets intangible_assets development_expenditure goodwill long_term_deferred_expenses deferred_tax_assets other_noncurrent_assets'.split())
            subtotal(b,'total_assets',['total_current_assets','total_noncurrent_assets'])
            subtotal(b,'total_current_liabilities','short_term_borrowings trading_financial_liabilities derivative_financial_liabilities notes_payable accounts_payable advances_from_customers contract_liabilities employee_benefits_payable taxes_payable interest_payable other_payables noncurrent_liabilities_due_within_one_year other_current_liabilities'.split())
            subtotal(b,'total_noncurrent_liabilities','long_term_borrowings bonds_payable lease_liabilities long_term_employee_benefits_payable provisions deferred_income deferred_tax_liabilities'.split())
            subtotal(b,'total_liabilities',['total_current_liabilities','total_noncurrent_liabilities'])
            subtotal(b,'parent_equity','share_capital other_equity_instruments capital_reserve accumulated_other_comprehensive_income special_reserve surplus_reserve retained_earnings'.split(),['treasury_stock'])
            subtotal(b,'total_equity',['parent_equity','noncontrolling_interest'])
            subtotal(b,'total_liabilities_and_equity',['total_liabilities','total_equity'])
            eq('balance sheet equation',b['total_assets'],b['total_liabilities_and_equity'])
            costs='cost_of_revenue taxes_and_surcharges selling_expenses administrative_expenses research_development_expenses finance_expenses'.split()
            gains='revenue investment_income other_income fair_value_change_income credit_impairment_loss asset_disposal_income'.split()
            if year<=2017:
                costs+=['impairment_loss']  # 2017 report presents loss as a deduction
            else:
                gains+=['impairment_loss']  # later formats present signed loss
            if 'total_operating_costs' in i:
                subtotal(i,'total_operating_costs',costs)
                eq('total_operating_revenue',i['total_operating_revenue'],i['revenue'])
            subtotal(i,'operating_profit',gains,costs)
            subtotal(i,'profit_before_tax',['operating_profit','nonoperating_income'],['nonoperating_expense'])
            subtotal(i,'net_profit',['profit_before_tax'],['income_tax_expense'])
            subtotal(i,'net_profit',['parent_net_profit','noncontrolling_profit'])
            if 'other_comprehensive_income' in i:
                subtotal(i,'comprehensive_income',['net_profit','other_comprehensive_income'])
            subtotal(i,'comprehensive_income',['parent_comprehensive_income','minority_comprehensive_income'])
            for prefix,ins,outs in [
                ('operating','cash_received_from_customers tax_refunds other_operating_inflows','cash_paid_to_suppliers cash_paid_to_employees cash_paid_for_taxes other_operating_outflows'),
                ('investing','investment_redemptions investment_income_received proceeds_from_long_term_asset_sales proceeds_from_disposals_of_subsidiaries other_investing_inflows','capital_expenditure investments_paid acquisition_cash_paid other_investing_outflows'),
                ('financing','equity_issuance_proceeds borrowings_proceeds other_financing_inflows','debt_repayments dividends_and_interest_paid other_financing_outflows')]:
                subtotal(c,prefix+'_inflows',ins.split())
                subtotal(c,prefix+'_outflows',outs.split())
                subtotal(c,prefix+'_cash_flow',[prefix+'_inflows'],[prefix+'_outflows'])
            subtotal(c,'net_change_in_cash',['operating_cash_flow','investing_cash_flow','financing_cash_flow','exchange_rate_effect'])
            subtotal(c,'ending_cash',['beginning_cash','net_change_in_cash'])
    return count
