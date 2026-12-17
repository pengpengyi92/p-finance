from pathlib import Path
import re,csv,json,collections
ROOT=Path(__file__).parent
IDX=json.loads((ROOT/'filing_index.json').read_text())
ST={'资产负债表':'balance','利润表':'income','现金流量表':'cashflow'}
NUM=r'[(-]?\d[\d,]*(?:\.\d+)?\)?|[-—–－]'
N=re.compile(r'^(?:'+NUM+r')$')
def val(s):
 return 0.0 if s in '-—–－' else (-1 if s.startswith('(') else 1)*float(s.strip('()').replace(',',''))
def title(pg):
 for l in pg.splitlines()[:22]:
  x=re.sub(r'\s','',l).replace('（','(').replace('）',')')
  m=re.fullmatch(r'(?:未经审计)?合并(资产负债表|利润表|现金流量表)(?:\(续\)|-续)?',x)
  if m:return ST[m[1]]
 return None
MAP={
'营业收入':'revenue','营业收入合计':'revenue','净利息收入':'net_interest_income','利息收入':'interest_income','利息支出':'interest_expense','净手续费及佣金收入':'net_fee_income','手续费及佣金收入':'fee_income','手续费及佣金支出':'fee_expense','营业支出':'operating_expenses','营业支出合计':'operating_expenses','业务及管理费':'administrative_expense','营业税金及附加':'taxes_and_surcharges','税金及附加':'taxes_and_surcharges','营业利润':'operating_profit','利润总额':'profit_before_tax','净利润':'net_income','所得税费用':'income_tax_expense','所得税':'income_tax_expense','信用减值损失':'credit_impairment_loss','资产减值损失':'asset_impairment_loss','其他资产减值损失':'other_asset_impairment_loss','归属于本行股东的净利润':'parent_net_income','本行股东的净利润':'parent_net_income','归属本行股东的净利润':'parent_net_income','资产合计':'total_assets','资产总计':'total_assets','负债合计':'total_liabilities','股东权益合计':'total_equity','所有者权益合计':'total_equity','客户存款':'deposits','贷款和垫款':'loans_and_advances','固定资产':'fixed_assets','使用权资产':'right_of_use_assets','无形资产':'intangible_assets','商誉':'goodwill','未分配利润':'retained_earnings','经营活动产生的现金流量净额':'operating_cash_flow','投资活动产生的现金流量净额':'investing_cash_flow','筹资活动产生的现金流量净额':'financing_cash_flow'}
ABS={'interest_expense','fee_expense','operating_expenses','administrative_expense','income_tax_expense','taxes_and_surcharges','credit_impairment_loss','asset_impairment_loss','other_asset_impairment_loss','capex_cash_paid'}
def canon(label,stmt):
 x=re.sub(r'^([一二三四五六七八九十]+、|加[:：]|减[:：])','',label)
 if stmt=='cashflow':
  if x.startswith('购建固定资产') and '现金' in x:return 'capex_cash_paid'
  if '期末现金及现金等价物余额' in x:return 'cash_and_equivalents_end'
  if '期初现金及现金等价物' in x:return 'cash_and_equivalents_begin'
  if '现金及现金等价物净' in x:return 'change_in_cash'
  if '汇率变动对现金' in x:return 'fx_effect_cash'
  return MAP.get(x) if '现金流量净额' in x else None
 return MAP.get(x)
def parse(line,ncols):
 parts=re.split(r'\s{2,}',line.strip())
 if len(parts)<ncols+1 or not all(N.fullmatch(x) for x in parts[-ncols:]):return None
 a=parts[:-ncols]
 if len(a)>1 and re.fullmatch(r'\d+(?:\([a-z0-9]+\))?',a[-1]):a=a[:-1]
 label=re.sub(r'\s','', ''.join(a)).replace('（','(').replace('）',')')
 if not re.search('[\u4e00-\u9fff]',label) or re.match(r'^\d',label) or '每股收益' in label:return None
 return label,[val(x) for x in parts[-ncols:]]
def split_dual(line):
 m=re.search(r'(?:不适用|'+NUM+r')\s{2,}(?:不适用|'+NUM+r')\s+(?=[\u4e00-\u9fff])',line)
 if m:return (line[:m.end()],line[m.end():])
 return (line,)
rows=[];problems=[]
for key,a in sorted(IDX.items()):
 p=(ROOT/'private_cache'/(key+'.txt'));pages=p.read_text().split('\f');year=int(key[:4]);q=int(key[-1]);date=f'{year}-{["03-31","06-30","09-30","12-31"][q-1]}'
 for stmt in ST.values():
  selected=[i for i,pg in enumerate(pages) if title(pg)==stmt]
  if not selected:problems.append((key,stmt,'no section'));continue
  # Some newer reports label only first of two consecutive statement pages.
  if len(selected)==1 and not (stmt=='balance' and q==4 and year<=2019):selected.append(selected[0]+1)
  ncols=4 if stmt=='income' and q==3 else 2
  if '人民币百万元' not in re.sub(r'\s','',pages[selected[0]]):problems.append((key,stmt,'unit'));continue
  raw={};core={}
  for i in selected:
   for line in pages[i].splitlines():
    for l in split_dual(line) if stmt=='balance' and q==4 and year<=2019 else (line,):
     d=parse(l,ncols)
     if d is None:continue
     label,values=d
     for idx,basis in [(0,'instant' if stmt=='balance' else ('annual' if q==4 else 'ytd'))]+([(2,'quarter')] if ncols==4 else []):
      v=values[idx];metric=canon(label,stmt)
      rec=dict(ticker='600036.SH',company='China Merchants Bank',industry='bank',period_end=date,statement=stmt,metric='reported:'+label,value=v,currency='CNY',unit='million',period_type=basis,source_url=a['source_url'],disclosed_on=a['disclosed_on'],source_page=i+1,source_label=label,scope='consolidated',value_note='reported sign; reporting dash interpreted as nil')
      raw.setdefault((label,basis),rec)
      if metric:
       b='instant' if metric in ('cash_and_equivalents_begin','cash_and_equivalents_end') else basis
       core.setdefault((metric,b),{**rec,'metric':metric,'period_type':b,'value':abs(v) if metric in ABS else v,'value_note':'expense/payment positive magnitude' if metric in ABS else 'source sign'})
  need={'income':['revenue','net_income','parent_net_income','operating_profit','net_interest_income','net_fee_income'],'balance':['total_assets','total_liabilities','total_equity'],'cashflow':['operating_cash_flow','investing_cash_flow','financing_cash_flow']}[stmt]
  d={m:r['value'] for (m,b),r in core.items()}
  miss=[m for m in need if m not in d]
  if miss:problems.append((key,stmt,miss))
  if stmt=='balance' and not miss and d['total_assets']!=d['total_liabilities']+d['total_equity']:problems.append((key,stmt,'identity',d))
  rows.extend(raw.values());rows.extend(core.values())
with (ROOT/'cmb_financial_facts.csv').open('w',newline='',encoding='utf8') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
print(len(rows));print(*problems,sep='\n')
(ROOT/'extraction_diagnostics.json').write_text(json.dumps({'facts':len(rows),'problems':problems},ensure_ascii=False,indent=2))
