from pathlib import Path
import re,csv,json,collections,datetime
ROOT=Path(__file__).parent
IDX=json.loads((ROOT/'filing_index.json').read_text())
TYPES={'资产负债表':'balance','利润表':'income','现金流量表':'cashflow'}
NUM=re.compile(r'^(?:[(-]?\d[\d,]*(?:\.\d+)?\)?|[-—–－])$')
def read_num(x):
 if x in ['-','—','–','－']: return 0
 if x.startswith('('):return -float(x.strip('()').replace(',',''))
 return float(x.replace(',',''))
def canonical(label):
 x=re.sub(r'^[一二三四五六七八九十]+、','',label)
 x=re.sub(r'^(加|减)[：:]','',x)
 if x in ('营业收入合计','营业收入'):return 'revenue'
 if x in ('营业支出合计','营业支出'):return 'operating_expenses'
 if x in ('准备前营业利润','减值损失前营业利润','拨备前营业利润','资产减值损失前营业利润'):return 'pre_provision_operating_profit'
 if x=='营业利润':return 'operating_profit'
 if x=='利润总额':return 'profit_before_tax'
 if x=='净利润':return 'net_income'
 if x=='利息收入':return 'interest_income'
 if x=='利息支出':return 'interest_expense'
 if x=='利息净收入':return 'net_interest_income'
 if x=='手续费及佣金净收入':return 'net_fee_income'
 if x=='手续费及佣金收入':return 'fee_income'
 if x=='手续费及佣金支出':return 'fee_expense'
 if x in ('业务及管理费','业务及管理费用'):return 'administrative_expense'
 if x=='所得税费用':return 'income_tax_expense'
 if x in ('税金及附加','营业税金及附加'):return 'taxes_and_surcharges'
 if x=='信用减值损失':return 'credit_impairment_loss'
 if x=='其他资产减值损失':return 'other_asset_impairment_loss'
 if x=='资产减值损失':return 'asset_impairment_loss'
 if x=='资产总计':return 'total_assets'
 if x=='负债合计':return 'total_liabilities'
 if x in ('股东权益合计','所有者权益合计','股东权益总计'):return 'total_equity'
 if x in ('现金及存放中央银行款项','现金及存放央行款项'):return 'cash_and_central_bank'
 if x=='发放贷款和垫款':return 'loans_and_advances'
 if x=='吸收存款':return 'deposits'
 if x=='固定资产':return 'fixed_assets'
 if x=='使用权资产':return 'right_of_use_assets'
 if x=='无形资产':return 'intangible_assets'
 if x=='商誉':return 'goodwill'
 if x=='未分配利润':return 'retained_earnings'
 if x=='应收账款':return 'accounts_receivable'
 if x=='应付账款':return 'accounts_payable'
 if x.startswith('经营活动') and '现金流量净额' in x:return 'operating_cash_flow'
 if x.startswith('投资活动') and '现金流量净额' in x:return 'investing_cash_flow'
 if x.startswith('筹资活动') and '现金流量净额' in x:return 'financing_cash_flow'
 if x.startswith('购建固定资产') and ('支付的现金' in x): return 'capex_cash_paid'
 if '期末现金及现金等价物余额' in x or '年末现金及现金等价物余额' in x:return 'cash_and_equivalents_end'
 if '年初现金及现金等价物余额' in x or '期初现金及现金等价物余额' in x:return 'cash_and_equivalents_begin'
 if '现金及现金等价物净' in x:return 'change_in_cash'
 if '汇率变动对现金及现金等价物的影响' in x:return 'fx_effect_cash'
 return None
ABS={'operating_expenses','administrative_expense','interest_expense','fee_expense','income_tax_expense','taxes_and_surcharges','credit_impairment_loss','asset_impairment_loss','capex_cash_paid'}
def pg_title(page):
 for l in page.splitlines()[:18]:
  x=re.sub(r'\s','',l).replace('（','(').replace('）',')')
  for cn,stmt in TYPES.items():
   if x in [cn,'合并'+cn,cn+'(续)','合并'+cn+'(续)']:
    return x,stmt
 return None,None
def section(pages,stmt):
 c=[(i,pg_title(pg)[0]) for i,pg in enumerate(pages) if pg_title(pg)[1]==stmt and not pg_title(pg)[0].endswith('(续)')]
 if not c:return []
 start,title=next(((i,t) for i,t in c if t.startswith('合并')),c[0])
 out=[(start,pages[start])]
 for j in range(start+1,len(pages)):
  t,s=pg_title(pages[j])
  if s==stmt and t==title+'(续)':out.append((j,pages[j]))
  else:break
 return out
def parse_rows(page,ncols):
 # Numeric row: rightmost N tokens, optional note-number column before them.
 prev=''
 for line in page.splitlines():
  original=line
  line=re.sub(r'(?<=\d),\s+(?=\d{3}(?:\b|,))',',',line)
  if '购建固定资产' in prev and ('的现金' in line or '支付的现金' in line): line=prev.strip()+line.lstrip()
  prev=original
  parts=re.split(r'\s{2,}',line.strip())
  if len(parts)<ncols+1:continue
  vals=parts[-ncols:]
  if not all(NUM.fullmatch(x) for x in vals):continue
  label_parts=parts[:-ncols]
  if len(label_parts)>1 and re.fullmatch(r'\d+(?:\(\d+\))?',label_parts[-1]): label_parts=label_parts[:-1]
  label=re.sub(r'\s','', ''.join(label_parts))
  if not re.search('[\u4e00-\u9fff]',label):continue
  if not label or '年' in label and re.match(r'^[12]\d{3}',label):continue
  if '每股收益' in label or '元/股' in label or '元／股' in label:continue
  yield label,[read_num(v) for v in vals],vals
def save(rows,path):
 fields=['ticker','company','industry','period_end','statement','metric','value','currency','unit','period_type','source_url','disclosed_on','source_page','source_label','scope','value_note']
 with path.open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def main():
 allrows=[];core=[];problems=[];labels=collections.Counter()
 for key,a in sorted(IDX.items()):
  p=(ROOT/'private_cache'/(key+'.txt'))
  if not p.exists():continue
  year=a['year'];q=int(a['quarter'][1]);date=f"{year}-{['03-31','06-30','09-30','12-31'][q-1]}"
  pages=p.read_text().split('\f')
  for stmt in TYPES.values():
   pg=section(pages,stmt)
   if not pg:problems.append((key,stmt,'missing section'));continue
   scope='consolidated' if pg_title(pg[0][1])[0].startswith('合并') else 'issuer_only_as_reported'
   ncols=4 if stmt=='income' and q==3 else (3 if key=='2018Q1' and stmt=='balance' else 2)
   # All report pages have millions currency unit.
   if '人民币百万元' not in pg[0][1].replace(' ',''):
    problems.append((key,stmt,'unit not recognized'));continue
   seen=set();coremap={}
   for page_number,text in pg:
    for label,values,tokens in parse_rows(text,ncols):
     labels[(stmt,label)]+=1
     idx=2 if ncols==4 else 0
     basis='instant' if stmt=='balance' else ('annual' if q==4 else 'ytd')
     rawval=values[idx]
     metric=canonical(label)
     entry=dict(ticker='000001.SZ',company='Ping An Bank',industry='bank',period_end=date,statement=stmt,metric='reported:'+label,value=rawval,currency='CNY',unit='million',period_type=basis,source_url=a['source_url'],disclosed_on=a['disclosed_on'],source_page=page_number+1,source_label=label,scope=scope,value_note='source sign as disclosed; dash treated as reported nil' if tokens[idx] in ['-','—','–','－'] else 'source sign as disclosed')
     # Duplicate labels generally appear in supplementary cash flow reconciliation; keep earliest main statement label.
     if label not in seen:
      allrows.append(entry);seen.add(label)
     if metric and metric not in coremap:
      # Exclude ambiguous supplemental rows whose metric belongs to another statement.
      if stmt=='cashflow' and metric not in ('operating_cash_flow','investing_cash_flow','financing_cash_flow','capex_cash_paid','cash_and_equivalents_end','cash_and_equivalents_begin','change_in_cash','fx_effect_cash'):continue
      if stmt=='balance' and metric in ('net_income','operating_profit'):continue
      if stmt=='income' and metric in ('total_equity','total_assets','total_liabilities'):continue
      row={**entry,'metric':metric,'value':abs(rawval) if metric in ABS else rawval}
      if metric in ('cash_and_equivalents_begin','cash_and_equivalents_end'): row['period_type']='instant'; row['value_note']+='; beginning/end balance embedded in cash-flow statement, not additive'
      if metric in ABS:row['value_note']+='; canonical expense/payment is positive magnitude'
      coremap[metric]=row
   if stmt=='income':
    need=['revenue','operating_profit','net_income','profit_before_tax','net_interest_income','administrative_expense','interest_income','interest_expense']
   elif stmt=='balance':need=['total_assets','total_liabilities','total_equity']
   else:need=['operating_cash_flow','investing_cash_flow','financing_cash_flow']
   miss=[m for m in need if m not in coremap]
   if miss:problems.append((key,stmt,miss))
   core.extend(coremap.values())
   # Net profit attributed to ordinary shareholders is not parent net profit. Use reported issuer total only.
 save(core,ROOT/'pingan_core.csv');save(allrows,ROOT/'pingan_filing_line_items.csv')
 (ROOT/'extraction_diagnostics.json').write_text(json.dumps({'problems':problems,'core_rows':len(core),'all_rows':len(allrows)},ensure_ascii=False,indent=2))
 print('core',len(core),'all',len(allrows),'problems',len(problems));print(*problems,sep='\n')
 with (ROOT/'labels.txt').open('w',encoding='utf-8') as f:
  for (stmt,label),n in labels.most_common():f.write(f'{stmt}\t{label}\t{n}\n')
if __name__=='__main__':main()
