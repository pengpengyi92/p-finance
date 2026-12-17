"""Transcribe numeric cells from the five official PDF text extracts.

Run after pdftotext -layout YEAR.pdf YEAR.txt; preserve the PDF page link and raw label.
The CSVs are authoritative; this utility is provided for independent reproduction.
"""
import argparse,csv,hashlib,re
from pathlib import Path
import extract_sources as ex
ROOT=Path(__file__).resolve().parent
URLS={
2017:'2018-03-27/1204519600.PDF',
2019:'2020-04-24/1207586823.PDF',
2021:'2022-03-29/1212707279.PDF',
2023:'2024-04-02/1219493133.PDF',
2025:'2026-03-24/1225026298.PDF',
}
PREFIX='https://static.cninfo.com.cn/finalpage/'
# Canonical field names are supplied for every observed monetary/EPS row.
MAP_TEXT='''
货币资金 cash_and_bank
以公允价值计量且其变动计入当期损益的金融资产 financial_assets_fvtpl_legacy
交易性金融资产 trading_financial_assets
衍生金融资产 derivative_financial_assets
应收票据 notes_receivable
应收账款 accounts_receivable
应收款项融资 receivables_financing
预付款项 prepayments
应收利息 interest_receivable
其他应收款 other_receivables
存货 inventories
一年内到期的非流动资产 noncurrent_assets_due_within_one_year
其他流动资产 other_current_assets
流动资产合计 total_current_assets
可供出售金融资产 available_for_sale_financial_assets
长期股权投资 long_term_equity_investments
其他权益工具投资 other_equity_investments
投资性房地产 investment_property
固定资产 property_plant_equipment
在建工程 construction_in_progress
工程物资 construction_materials
使用权资产 right_of_use_assets
无形资产 intangible_assets
开发支出 development_expenditure
商誉 goodwill
长期待摊费用 long_term_deferred_expenses
递延所得税资产 deferred_tax_assets
其他非流动资产 other_noncurrent_assets
非流动资产合计 total_noncurrent_assets
资产总计 total_assets
短期借款 short_term_borrowings
交易性金融负债 trading_financial_liabilities
衍生金融负债 derivative_financial_liabilities
应付票据 notes_payable
应付账款 accounts_payable
预收款项 advances_from_customers
合同负债 contract_liabilities
应付职工薪酬 employee_benefits_payable
应交税费 taxes_payable
应付利息 interest_payable
其中：应付利息 interest_payable_included
其他应付款 other_payables
一年内到期的非流动负债 noncurrent_liabilities_due_within_one_year
其他流动负债 other_current_liabilities
流动负债合计 total_current_liabilities
长期借款 long_term_borrowings
应付债券 bonds_payable
租赁负债 lease_liabilities
长期应付职工薪酬 long_term_employee_benefits_payable
预计负债 provisions
递延收益 deferred_income
递延所得税负债 deferred_tax_liabilities
非流动负债合计 total_noncurrent_liabilities
负债合计 total_liabilities
股本 share_capital
其他权益工具 other_equity_instruments
资本公积 capital_reserve
减：库存股 treasury_stock
其他综合收益 accumulated_other_comprehensive_income
专项储备 special_reserve
盈余公积 surplus_reserve
未分配利润 retained_earnings
归属于母公司股东权益合计 parent_equity
归属母公司股东权益合计 parent_equity
归属于母公司所有者权益合计 parent_equity
少数股东权益 noncontrolling_interest
股东权益合计 total_equity
所有者权益合计 total_equity
负债和股东权益总计 total_liabilities_and_equity
负债和所有者权益总计 total_liabilities_and_equity
营业总收入 total_operating_revenue
营业收入 revenue
营业总成本 total_operating_costs
营业成本 cost_of_revenue
税金及附加 taxes_and_surcharges
销售费用 selling_expenses
管理费用 administrative_expenses
研发费用 research_development_expenses
财务费用 finance_expenses
利息费用 interest_expense
利息收入 interest_income
资产减值损失 impairment_loss
投资收益 investment_income
对联营企业的投资收益 associate_joint_venture_income
对联营企业和合营企业 associate_joint_venture_income
对联营企业和合营企 associate_joint_venture_income
对联营企业和合营企业的投资收益 associate_joint_venture_income
公允价值变动收益 fair_value_change_income
信用减值损失 credit_impairment_loss
资产处置收益 asset_disposal_income
其他收益 other_income
营业利润 operating_profit
营业外收入 nonoperating_income
营业外支出 nonoperating_expense
利润总额 profit_before_tax
所得税费用 income_tax_expense
净利润 net_profit
持续经营净利润 continuing_operations_profit
归属于母公司股东的净利润 parent_net_profit
归属于母公司所有者的净利润 parent_net_profit
少数股东损益 noncontrolling_profit
其他综合收益的税后净额 other_comprehensive_income
归属母公司所有者的其他综合收益 parent_other_comprehensive_income
归属于母公司股东的其他综合收益的税后净额 parent_other_comprehensive_income
以后不能重分类进损益的其他综合收益 nonreclassifiable_oci
不能重分类进损益的其他综 nonreclassifiable_oci
不能重分类进损益的其他 nonreclassifiable_oci
将重分类进损益的其他综合 reclassifiable_oci
将重分类进损益的其他综 reclassifiable_oci
其他权益工具投资公允价 equity_instrument_fair_value_oci
其他权益工具投资公允价值变动 equity_instrument_fair_value_oci
外币财务报表折算差额 currency_translation_oci
现金流量套期储备 cash_flow_hedge_oci
归属于少数股东的其他综合收益的税后净额 minority_oci
综合收益总额 comprehensive_income
归属于母公司股东的综合收益总额 parent_comprehensive_income
归属于母公司所有者的综合收益 parent_comprehensive_income
归属于少数股东的综合收益总额 minority_comprehensive_income
基本每股收益 basic_eps
稀释每股收益 diluted_eps
销售商品、提供劳务收到的现金 cash_received_from_customers
收到的税费返还 tax_refunds
收到其他与经营活动有关的现金 other_operating_inflows
经营活动现金流入小计 operating_inflows
购买商品、接受劳务支付的现金 cash_paid_to_suppliers
支付给职工以及为职工支付的现金 cash_paid_to_employees
支付给职工以及为职工支付的现 cash_paid_to_employees
支付的各项税费 cash_paid_for_taxes
支付其他与经营活动有关的现金 other_operating_outflows
经营活动现金流出小计 operating_outflows
经营活动产生的现金流量净额 operating_cash_flow
收回投资收到的现金 investment_redemptions
收回投资所收到的现金 investment_redemptions
取得投资收益收到的现金 investment_income_received
处置固定资产及其他长期资产收回的现金净额 proceeds_from_long_term_asset_sales
处置固定资产、无形资产和其他长期资产收回的现金净额 proceeds_from_long_term_asset_sales
处置固定资产、无形资产和其他 proceeds_from_long_term_asset_sales
处置子公司及其他营业单位收到的现金净额 proceeds_from_disposals_of_subsidiaries
收到其他与投资活动有关的现金 other_investing_inflows
投资活动现金流入小计 investing_inflows
购建固定资产、无形资产及其他长期资产所支付的现金 capital_expenditure
购建固定资产、无形资产和其他长期资产支付的现金 capital_expenditure
购建固定资产、无形资产和其他 capital_expenditure
投资支付的现金 investments_paid
取得子公司及其他营业单位支付的现金净额 acquisition_cash_paid
支付其他与投资活动有关的现金 other_investing_outflows
投资活动现金流出小计 investing_outflows
投资活动产生的现金流量净额 investing_cash_flow
吸收投资收到的现金 equity_issuance_proceeds
子公司吸收少数股东投资收到的现金 minority_equity_proceeds_included
子公司吸收少数股东投资 minority_equity_proceeds_included
取得借款收到的现金 borrowings_proceeds
取得借款所收到的现金 borrowings_proceeds
收到其他与筹资活动有关的现金 other_financing_inflows
筹资活动现金流入小计 financing_inflows
偿还债务支付的现金 debt_repayments
分配股利、利润或偿付利息支付的现金 dividends_and_interest_paid
分配股利、利润或偿付利息支付 dividends_and_interest_paid
子公司支付给少数股东的股利、利润 minority_dividends_included
子公司支付给少数股东的 minority_dividends_included
支付其他与筹资活动有关的现金 other_financing_outflows
筹资活动现金流出小计 financing_outflows
筹资活动产生的现金流量净额 financing_cash_flow
汇率变动对现金及现金等价物的影响 exchange_rate_effect
汇率变动对现金及现金等价物的 exchange_rate_effect
现金及现金等价物净增加额 net_change_in_cash
现金及现金等价物净减少额 net_change_in_cash
现金及现金等价物净（减少）/增加额 net_change_in_cash
年初现金及现金等价物余额 beginning_cash
期初现金及现金等价物余额 beginning_cash
年末现金及现金等价物余额 ending_cash
期末现金及现金等价物余额 ending_cash
'''
MAPPING=dict(l.split() for l in MAP_TEXT.splitlines() if l)
def canonical(label,stmt,y):
    if label=='其中：应付利息': return MAPPING[label]
    name=re.sub(r'^(?:[一二三四五六七八九]、|（[一二三四五六七八九]）|\d+\.|其中：|加：|减：)+','',label)
    if label=='减：库存股': return 'treasury_stock'
    name=name.split('（损失')[0].split('（亏损')[0].split('（净亏损')[0]
    name=name.replace('收到的其他与','收到其他与').replace('支付的其他与','支付其他与')
    if name not in MAPPING: raise KeyError((y,stmt,label,name))
    return MAPPING[name]
def run(path):
    ex.SOURCE_DIR=path
    all_data={s:[] for s in ex.ST}
    manifest=[]
    for y,groups in ex.PAGES.items():
        url=PREFIX+URLS[y]
        manifest.append(dict(report_year=y,coverage=f'{y-1},{y}',source_url=url,pdf_sha256=hashlib.sha256((path/f'{y}.pdf').read_bytes()).hexdigest(),balance_pages=str(groups[0]),income_pages=str(groups[1]),cashflow_pages=str(groups[2])))
        for stmt,pages in zip(ex.ST,groups):
            for page,section,label,current,prior in ex.extract(y,stmt,pages):
                key=canonical(label,stmt,y)
                # Assign totals to dedicated sections, separate from components.
                if key in ('total_assets','total_liabilities','total_liabilities_and_equity'): section='totals'
                if stmt=='income_statement' and key in ('basic_eps','diluted_eps'): section='eps'
                for fy,v in [(y,current),(y-1,prior)]:
                    if v is None: continue
                    all_data[stmt].append(dict(ticker='300037.SZ',fiscal_year=fy,section=section,line_item=key,value=v,unit='CNY_per_share' if section=='eps' else 'CNY_yuan',report_year=y,presentation='current' if fy==y else 'comparative',source_kind='audited_consolidated_statement',source_url=url+f'#page={page}',source_label=label))
    def write(path, rows):
        with path.open('w',encoding='utf-8',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    for s,rows in all_data.items():
        rows.sort(key=lambda r:(r['fiscal_year'],r['section'],r['line_item']))
        keys=[(r['fiscal_year'],r['section'],r['line_item']) for r in rows]
        assert len(set(keys))==len(keys),(s,'duplicate')
        write(ROOT/'data'/f'{s}.csv',rows)
        print(s,len(rows))
    write(ROOT/'source_manifest.csv',manifest)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source_dir',type=Path);run(p.parse_args().source_dir)
