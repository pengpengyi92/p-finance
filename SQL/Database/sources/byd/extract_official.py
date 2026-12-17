"""Extract consolidated statement line items from official filed reports, not a vendor."""
import pathlib, json, csv, re, collections, math, sys
ROOT=pathlib.Path(__file__).parent
INDEX=json.loads((ROOT/'filing_index.json').read_text())
END={1:'03-31',2:'06-30',3:'09-30',4:'12-31'}
# Start-anchored line predicates; capture first amount from a known reported line, including wrapped labels.
MAP={
 'income':{
  'revenue':r'^营业总?收入$','cost_of_revenue':r'^营业成本$','operating_profit':r'^营业利润','profit_before_tax':r'^利润总额','net_income':r'^净利润','parent_net_income':r'^归属于母公司(?:所有者|股东)的?净利润','income_tax_expense':r'^所得税费用','selling_expense':r'^销售费用','administrative_expense':r'^管理费用','research_development_expense':r'^研发费用','finance_expense':r'^财务费用','operating_cost':r'^营业总成本','business_tax_and_surcharges':r'^税金及附加|^营业税金及附加','investment_income':r'^投资收益','other_income':r'^其他收益','fair_value_change_income':r'^公允价值变动收益','basic_eps':r'^基本每股收益','diluted_eps':r'^稀释每股收益','interest_expense':r'^利息费用','interest_income':r'^利息收入','non_operating_income':r'^营业外收入','non_operating_expense':r'^营业外支出','credit_impairment_loss':r'^信用减值损失','asset_impairment_loss':r'^资产减值损失','minority_profit':r'^少数股东损益','comprehensive_income':r'^综合收益总额'},
 'balance':{
  'total_assets':r'^资产总计$','total_liabilities':r'^负债合计$','total_equity':r'^(所有者权益|股东权益)合计$','parent_equity':r'^归属于母公司(?:所有者权益|股东权益)合计$','current_assets':r'^流动资产合计$','current_liabilities':r'^流动负债合计$','cash':r'^货币资金$','receivables':r'^应收账款$','inventory':r'^存货$','payables':r'^应付账款$','fixed_assets':r'^固定资产$','short_term_borrowings':r'^短期借款$','long_term_borrowings':r'^长期借款$','noncurrent_assets':r'^非流动资产合计$','noncurrent_liabilities':r'^非流动负债合计$','intangible_assets':r'^无形资产$','goodwill':r'^商誉$','construction_in_progress':r'^在建工程$','contract_liabilities':r'^合同负债$','capital_reserve':r'^资本公积$','retained_earnings':r'^未分配利润$','minority_equity':r'^少数股东权益$','bonds_payable':r'^应付债券$','lease_liabilities':r'^租赁负债$'},
 'cashflow':{
  'operating_cash_flow':r'^经营活动产生的现金流量净额','investing_cash_flow':r'^投资活动(?:产生|使用).{0,12}现金流量净额','financing_cash_flow':r'^筹资活动.{0,15}现金流量净额','capex_cash_paid':r'^购建固定资产、无形资产和其他','cash_and_equivalents':r'^(期末|年末)现金及现金等价物余额','net_change_cash':r'^现金及现金等价物净.{0,12}额','fx_effect':r'^汇率变动对现金(?:及现金等价物)?的影响','operating_cash_inflow':r'^经营活动现金流入小计','operating_cash_outflow':r'^经营活动现金流出小计','investing_cash_inflow':r'^投资活动现金流入小计','investing_cash_outflow':r'^投资活动现金流出小计','financing_cash_inflow':r'^筹资活动现金流入小计','financing_cash_outflow':r'^筹资活动现金流出小计','sales_cash_received':r'^销售商品、提供(?:劳务|服务)收到的现金','purchase_cash_paid':r'^购买商品、接受(?:劳务|服务)支付的现金','employee_cash_paid':r'^支付给职工(?:以及|及)为职工支付的现金','tax_cash_paid':r'^支付的各项税费','debt_cash_received':r'^取得借款收到的现金','debt_cash_repaid':r'^偿还债务支付的现金','investment_cash_paid':r'^投资支付的现金','dividends_interest_paid':r'^分配股利、利润或偿付利息支付的现金'}
}
HEAD=re.compile(r'^\s*\d+[、.]\s*(合并|母公司|公司).{0,16}(资产负债表|利润表|现金流量表|所有者权益变动表|股东权益变动表)\s*$')
# Only numeric tokens with comma/decimal or parenthesized numbers; distinguish tiny reference numbers from amounts.
NUM=re.compile(r'(?<![\w,])(?:[-−－]?\(?\d{1,3}(?:,\d{3})+(?:\.\d+)?\)?|[-−－]?\(?\d+\.\d+\)?)(?![\w,])')
NOTE=re.compile(r'\s+(?:\d+(?:\.\d+)?(?:\([\d]+\))?|[一二三四五六七八九十]+[、.][\d]+)\s*$')
def normalize_label(raw):
 raw=re.sub(r'\s+','',raw).strip('：:')
 # prefixes e.g. 三、/1./减：/加：/其中：; strip from start only.
 for _ in range(3): raw=re.sub(r'^(?:[一二三四五六七八九十]+[、.]|\(?\d+\)?[、.]|[（(][一二三四五六七八九十]+[）)]|(?:其中|加|减)[:：])','',raw)
 return raw
def as_num(s):
 return float(s.replace(',','').replace('－','-').replace('−','-').replace('(','-').replace(')',''))
def parse(f, key, meta):
 pages=f.read_text().split('\f')
 lines=[]; page_idx=[]
 for i,p in enumerate(pages,1): 
  for l in p.splitlines(): lines.append(l); page_idx.append(i)
 heads=[(i,HEAD.match(l).group(2)) for i,l in enumerate(lines) if HEAD.match(l)]
 data=[]
 year=int(key[:4]); q=int(key[-1]); pd=f'{year}-{END[q]}'
 # Second & fourth quarter reports 2022 onward indicate CNY thousands, not yuan.
 scale=1000 if year>=2022 and q in (2,4) else 1
 selected={}
 for ix,(i,kind) in enumerate(heads):
  h=lines[i].strip()
  if not re.match(r'^\s*\d+[、.]\s*合并',h):continue
  if '本报告期利润表' in h:continue
  statement={'资产负债表':'balance','利润表':'income','现金流量表':'cashflow'}.get(kind)
  if statement and statement not in selected:
   stop=heads[ix+1][0] if ix+1<len(heads) else min(len(lines),i+380)
   selected[statement]=(i,stop)
 if len(selected)!=3: print('bad heads', key, selected, file=sys.stderr)
 for statement,(i,stop) in selected.items():
  found={}
  # Some recent quarterly reports only have 3 financial statements; stop at the end of cashflow balance, BS totals or income statement EPS/OCI.
  for j in range(i+1,stop):
   line=lines[j]
   # only first table, ignoring trailing comparative table / notes
   if statement=='cashflow' and '现金及现金等价物余额' in line and re.search(r'(期末|年末)',line) and NUM.search(line): stop=min(stop,j+1)
   if j>=stop:break
   # Find label preceding first monetary-looking number; support lines where amounts follow split label on next line.
   parts=list(NUM.finditer(line))
   if parts:
    raw=line[:parts[0].start()].strip(); raw=NOTE.sub('',raw).strip()
    if not raw or not re.search(r'[\u4e00-\u9fff]',raw):continue
    amount_line=line; amounts=parts; amount_page=page_idx[j]
   else:
    raw=line.strip()
    if not re.search(r'[\u4e00-\u9fff]',raw) or re.search(r'\d,\d',raw):continue
    if not any(re.match(p,normalize_label(raw)) for p in MAP[statement].values()):continue
    # wrapped label: number-only line or text fragment before next monetary tokens
    matched=False
    for k in range(j+1,min(j+4,stop)):
     nl=lines[k]; parts=list(NUM.finditer(nl))
     if parts:
      before=nl[:parts[0].start()].strip()
      if before and re.search(r'[\u4e00-\u9fff]',before) and not re.match(r'^(?:期资|长期资|列\)|列）|资产支付|现金|损|股东|的现金|付的现金)',before):break
      amount_line=nl; amounts=parts; raw+=before; amount_page=page_idx[k];matched=True;break
    if not matched:continue
   label=normalize_label(raw)
   # Check exact known labels; avoid later duplicate line of parent or subtotal.
   metric=next((m for m,p in MAP[statement].items() if re.match(p,label)),None)
   if not metric:
    # Preserve reliably read full table lines with two reported numeric cells.
    # Do not try to infer omitted/dash amounts, wrapped headings, or lines with footnotes only.
    if len(amounts)<2 or not re.search(r'[\u4e00-\u9fff]',label) or len(label)>65 or label.endswith(('：',':')) or '年' in label[:5] or re.search(r'负责人|董事长|法定代表人|编制单位|附注|比亚迪|项目',label):continue
    if statement=='income' and label.startswith(('营业收入','营业总收入')):continue
    metric='filing_'+label
   if metric in found:continue
   # Two values normally present. A single numeric might be prior-year-only; conservatively omit.
   if len(amounts)<2:continue
   try: val=as_num(amounts[0].group())
   except ValueError:continue
   eps=metric in ('basic_eps','diluted_eps')
   val=val if eps else val*scale
   ptype='instant' if statement=='balance' or metric=='cash_and_equivalents' or (statement=='cashflow' and re.search(r'^(?:期初|年初|期末|年末)现金',label)) else ('annual' if q==4 else 'ytd')
   found[metric]=dict(ticker='002594.SZ',company='BYD',industry='Automotive',period_end=pd,statement=statement,metric=metric,value=val,currency='CNY',unit='CNY/share' if eps else 'CNY',period_type=ptype,source_url=meta['source_url'],disclosed_on=meta['disclosed_on'],raw_metric=label,source_page=amount_page,source_unit='CNY/share' if eps else ('thousand CNY' if scale==1000 else 'CNY'),evidence_status='PRIMARY_FILING_EXTRACTED')
  data.extend(found.values())
 return data
if __name__=='__main__':
 rows=[]
 for key,meta in sorted(INDEX.items()):
  rows.extend(parse(ROOT/'private_cache'/f'{key}.txt',key,meta))
 cols=['ticker','company','industry','period_end','statement','metric','value','currency','unit','period_type','source_url','disclosed_on','raw_metric','source_page','source_unit','evidence_status']
 with (ROOT/'byd_official_facts.csv').open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=cols);w.writeheader();w.writerows(rows)
 print('ROWS',len(rows))
 for s in MAP:
  print(s, 'periods',len(set(r['period_end'] for r in rows if r['statement']==s)), 'rows',sum(r['statement']==s for r in rows))
  print(collections.Counter(r['metric'] for r in rows if r['statement']==s and not r['metric'].startswith('filing_')))
