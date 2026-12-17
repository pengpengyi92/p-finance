from pathlib import Path
import re,csv,json,collections
ROOT=Path(__file__).parent
IDX=json.loads((ROOT/'filing_index.json').read_text());FULL=json.loads((ROOT/'full_index.json').read_text())
N=r'(?:\(?-?\d[\d,]*(?:\.\d+)?\)?|[–—−-])'
def value(x):
 return 0. if x in '–—−-' else (-1 if x.startswith('(') else 1)*float(x.strip('()').replace(',',''))
def norm(s):return re.sub(r'\s+',' ',re.sub(r'(?:\.\s*){2,}',' ',s)).strip()
def canon(label,stmt):
 x=label.lower().strip()
 if stmt=='income':
  if x in ('revenue','revenues','total revenues','total revenue'):return 'revenue'
  if x.startswith('cost of revenue'):return 'cost_of_revenue'
  if x=='gross profit':return 'gross_profit'
  if x.startswith('selling and marketing expense'):return 'selling_expense'
  if x.startswith('research and development expense'):return 'research_development_expense'
  if x.startswith('general and administrative expense'):return 'administrative_expense'
  if x.startswith('operating ') and ('profit' in x or 'loss' in x):return 'operating_profit'
  if ('profit' in x or 'loss' in x) and 'before income tax' in x:return 'profit_before_tax'
  if x.startswith('income tax') and ('expense' in x or 'credit' in x):return 'income_tax_expense'
  if re.fullmatch(r'[()\w/ ]+(?:for the (?:year|period|year/period))',x) and ('profit' in x or 'loss' in x):return 'net_income'
  if x in ('equity holders of the company','shareholders of the company','owners of the company'):return 'parent_net_income'
  if x=='finance costs':return 'finance_expense'
  if x=='finance income':return 'finance_income'
 if stmt=='balance':
  m={'total assets':'total_assets','total liabilities':'total_liabilities','total equity':'total_equity','current assets':'current_assets','current liabilities':'current_liabilities','non-current assets':'noncurrent_assets','non-current liabilities':'noncurrent_liabilities','property, plant and equipment':'fixed_assets','intangible assets':'intangible_assets','inventories':'inventory','trade receivables':'accounts_receivable','trade payables':'accounts_payable','cash and cash equivalents':'cash_and_equivalents','goodwill':'goodwill','right-of-use assets':'right_of_use_assets'}
  return m.get(x)
 if stmt=='cashflow':
  if x.startswith('net cash') and x.endswith('operating activities'):return 'operating_cash_flow'
  if x.startswith('net cash') and x.endswith('investing activities'):return 'investing_cash_flow'
  if x.startswith('net cash') and x.endswith('financing activities'):return 'financing_cash_flow'
  if x.startswith('net ') and 'cash and cash equivalents' in x:return 'net_change_cash'
  if 'cash and cash equivalents at the beginning' in x:return 'cash_and_equivalents_begin'
  if 'cash and cash equivalents at the end' in x:return 'cash_and_equivalents_end'
  if x.startswith(('purchase of property, plant and equipment','purchases of property, plant and equipment','purchase or prepayments of property, plant and equipment','purchases or prepayments of property, plant and equipment','purchases and prepayments of property, plant and equipment','purchases or prepayment of property, plant and equipment')):return 'capex_cash_paid'
  if x.startswith(('purchase of intangible assets','purchases of intangible assets')):return 'cash_paid_intangibles'
  if x.startswith('exchange ') and 'cash and cash equivalents' in x:return 'fx_effect_cash'
 return None
ABS={'cost_of_revenue','selling_expense','research_development_expense','administrative_expense','capex_cash_paid','cash_paid_intangibles'}
def numrow(l,ncol):
 # Find exactly n right-most numeric values; notes are before those values.
 m=re.search(r'(?<!\S)('+N+r'(?:\s+'+N+r'){'+str(ncol-1)+r'})\s*$',l)
 if not m:return None
 prefix=l[:m.start()].strip()
 prefix=re.sub(r'\s{2,}\d+(?:[&.,]\d+)*(?:\([a-z0-9]+\))?\s*$','',prefix)
 # Dot-guides in prospectus can include note separated by a single space.
 prefix=re.sub(r'(?:\.\s*){2,}\s*\d+(?:[&.,]\d+)*(?:\([a-z0-9]+\))?\s*$','',prefix)
 label=norm(prefix)
 return label,[value(x) for x in m[1].split()]
def rows_for(pg,ncol,stmt):
 prior='';section='';rev_section=False
 for l in pg.splitlines():
  s=norm(l); low=s.lower()
  if not s:prior='';continue
  if stmt=='balance' and low in ('current assets','non-current assets','current liabilities','non-current liabilities'):section=s;prior='';continue
  if stmt=='income' and re.fullmatch(r'revenues?\s*(?:\d+)?',low):rev_section=True;prior='';continue
  parsed=numrow(l,ncol)
  if parsed is None:
   if s and re.search(r'[a-zA-Z]',s) and len(s)<110:prior=s
   continue
  label,vals=parsed
  if not label:
   if stmt=='balance' and section:label=section;section=''
   elif stmt=='income' and rev_section:label='Revenues';rev_section=False
   else:prior='';continue
  elif prior and (label[0].islower() or (stmt=='cashflow' and prior.lower().startswith('net cash'))):
   label=norm(prior+' '+label)
  prior=''
  if any(x in label.lower() for x in ('per share','rmb in','note ','year ended','months ended','as of','annual report','interim report')):continue
  if not re.search('[a-zA-Z]',label):continue
  if stmt=='income' and label.startswith('Cost of revenue'):rev_section=False
  yield label,vals
def choose(pages,stmt):
 pattern={'income':r'(?:INTERIM )?(?:CONDENSED )?CONSOLIDATED INCOME STATEMENTS?','balance':r'(?:INTERIM )?(?:CONDENSED )?CONSOLIDATED STATEMENTS? OF FINANCIAL POSITION','cashflow':r'(?:INTERIM )?(?:CONDENSED )?CONSOLIDATED STATEMENTS? OF CASH FLOWS?'}[stmt]
 return [(i,p) for i,p in enumerate(pages) if re.search(pattern,p[:450]) and ('RMB in thousands' in p[:1300] or re.search(r'RMB[’\']\s*000',p[:1300]))]
def cols(pg,stmt,q):
 # dates on the last header row, before the currency marker
 h=re.split(r'\(RMB in\s+thousands\)',pg,maxsplit=1)[0]
 years=re.findall(r'\b20\d{2}\b',h[-250:])
 if stmt=='income' and q==2 and len(years)>=4:return 4
 if stmt=='income' and q in (1,3):
  return 3 if len(years)>=3 else 2
 if stmt=='balance':
  return 3 if q!=4 and len(years)>=3 else 2
 return 2
OUT={};diagnostics=[]
def emit(a,pgnum,stmt,label,v,key,basis,value_note='reported sign',raw=True):
 date=key[:4]+'-'+['03-31','06-30','09-30','12-31'][int(key[-1])-1]
 rec=dict(ticker='3690.HK',company='Meituan',industry='consumer_internet',period_end=date,statement=stmt,metric='reported:'+label,value=v,currency='CNY',unit='thousand',period_type=basis,source_url=a['source_url'],disclosed_on=a['disclosed_on'],source_page=pgnum,source_label=label,scope='consolidated',value_note=value_note)
 if raw:OUT.setdefault((date,stmt,rec['metric'],basis,a['disclosed_on']),rec)
 m=canon(label,stmt)
 if m:
  b='instant' if m in ('cash_and_equivalents_begin','cash_and_equivalents_end') else basis
  if m in ABS:v=abs(v)
  if m in ('finance_expense','income_tax_expense'):v=-v
  r={**rec,'metric':m,'value':v,'period_type':b,'value_note':value_note+'; canonical expense magnitude/sign' if m in ABS or m in ('finance_expense','income_tax_expense') else value_note}
  OUT.setdefault((date,stmt,m,b,a['disclosed_on']),r)
def extract(a,pages,pglist,stmt,ncol,spec,note):
 for i,g in pglist:
  seen=set()
  for label,vals in rows_for(g,ncol,stmt):
   # Exclude duplicate labels in asset/liability sections as canonical first wins.
   if label in seen:continue
   seen.add(label)
   for idx,k,b in spec:
    emit(a,i+1,stmt,label,vals[idx],k,b,note)
# Prospectus exact fiscal annual columns, original report page labels.
p=(ROOT/'private_cache/prospectus.txt').read_text().split('\f')
for stmt,pgnums,n in [('income',[451],5),('balance',[453,454],4),('cashflow',[457,458],5)]:
 extract(IDX['prospectus'],p,[(i-1,p[i-1]) for i in pgnums],stmt,n,[(1,'2016Q4','instant' if stmt=='balance' else 'annual'),(2,'2017Q4','instant' if stmt=='balance' else 'annual')],'IPO prospectus historical audited annual disclosure; not a discrete fourth quarter')
# Quarterly results and financial position.
for key,a in sorted(IDX.items()):
 if key=='prospectus':continue
 q=int(key[-1]);y=int(key[:4]);pages=(ROOT/'private_cache'/(key+'.txt')).read_text().split('\f')
 for stmt in ['income','balance']:
  pglist=choose(pages,stmt)
  if not pglist:diagnostics.append((key,stmt,'statement missing'));continue
  n=cols(pglist[0][1],stmt,q)
  if stmt=='balance':
   spec=[(0,key,'instant')]
   if key=='2018Q3' and n==3:spec.append((2,'2018Q2','instant'))
  elif q==2:
   spec=[(0,key,'quarter'),(2,key,'ytd')] if n==4 else [(0,key,'ytd')]
   if key=='2019Q2' and n==4:spec.extend([(1,'2018Q2','quarter'),(3,'2018Q2','ytd')])
  elif q==4:spec=[(0,key,'annual')]
  else:
   spec=[(0,key,'quarter')]
   if key=='2018Q3':spec.extend([(1,'2017Q3','quarter'),(2,'2018Q2','quarter')])
   if key=='2019Q1':spec.append((1,'2018Q1','quarter'))
   # Q4 in next year's Q1 comparative, only when header explicitly states December 31.
   if q==1 and n==3 and 'December 31' in pglist[0][1][:750] and y>=2020:spec.append((2,f'{y-1}Q4','quarter'))
  extract(a,pages,pglist,stmt,n,spec,'issuer results announcement, fiscal column as indicated')
 # Cash-flow table in management analysis: quarterly Q1/Q2/Q3 and first 6 months when available.
 if q in (1,2,3):
  cfs=[(i,g) for i,g in enumerate(pages) if re.search(r'table sets forth our cash flows',g,re.I) and ('operating activities' in g.lower() and 'financing activities' in g.lower())]
  if cfs:
   i,g=cfs[0];n=2 if q==2 and 'Six Months' in g[:1100] else 1
   spec=[(0,key,'quarter')]+([(1,key,'ytd')] if n==2 else [])
   # only canonical cash figures, exclude narrative paragraphs.
   for label,vals in rows_for(g,n,'cashflow'):
    if canon(label,'cashflow'):
     for idx,k,b in spec:emit(a,i+1,'cashflow',label,vals[idx],k,b,'issuer management cash flow summary')
  else:diagnostics.append((key,'cashflow','quarterly summary unavailable'))
 # Some early quarterly announcements explicitly disclose rounded cash purchases in the
 # investing cash flows discussion. Preserve the stated precision, not invented exact digits.
 if q in (1,3):
  for i,g in enumerate(pages):
   if "investing activities" not in g.lower():continue
   m=re.search(r'purchase of property, plant and equipment of RMB\s*([\d.]+)\s*(million|billion)',re.sub(r'\s+',' ',g),re.I)
   if m:
    amount=float(m[1])*(1000 if m[2].lower()=='million' else 1000000)
    emit(a,i+1,'cashflow','Purchase of property, plant and equipment',-amount,key,'quarter',f'issuer investing cash flow discussion; rounded as reported RMB {m[1]} {m[2]}')
    break
 # On interim & annual results use the official condensed statements, not prose.
 if q in (2,4):
  pglist=choose(pages,'cashflow')
  if pglist:extract(a,pages,pglist,'cashflow',2,[(0,key,'annual' if q==4 else 'ytd')],'condensed consolidated cash flow statement')
# Detailed cashflow from annual/interim financial reports, plus first 2018 interim income/BS.
for key,a in sorted(FULL.items()):
 k=key[:6];q=int(k[-1]);p=(ROOT/'private_cache'/(key+'.txt'))
 if not p.exists():continue
 pages=p.read_text().split('\f')
 for stmt in (['cashflow','balance','income'] if k=='2018Q2' else ['cashflow']):
  pglist=choose(pages,stmt)
  if not pglist:diagnostics.append((k,stmt,'full report table unavailable'));continue
  n=4 if stmt=='income' and len(re.findall(r'\b201[78]\b',pglist[0][1][:950]))>=4 else 2
  spec=[(0,k,'instant' if stmt=='balance' else 'annual' if q==4 else 'ytd')]
  if k=='2018Q2' and stmt in ('income','cashflow'):spec.append((1,'2017Q2','ytd'))
  if stmt=='income' and n==4:spec=[(0,k,'quarter'),(2,k,'ytd')]
  extract(a,pages,pglist,stmt,n,spec,'full annual/interim report detailed financial statement')
rows=list(OUT.values())
with (ROOT/'meituan_financial_facts.csv').open('w',newline='',encoding='utf8') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
# Check coverage of core fields; the full dataset may contain statement scope gaps.
cov=collections.defaultdict(set);bs=collections.defaultdict(dict)
for r in rows:
 if not r['metric'].startswith('reported:'):
  cov[(r['period_end'],r['statement'],r['period_type'])].add(r['metric'])
  if r['statement']=='balance':bs[r['period_end']][r['metric']]=r['value']
for period,d in sorted(bs.items()):
 if all(x in d for x in ('total_assets','total_liabilities','total_equity')) and d['total_assets']!=d['total_liabilities']+d['total_equity']:diagnostics.append((period,'identity',d))
for (date,stmt,b),ms in sorted(cov.items()):
 need={'income':{'revenue','gross_profit','operating_profit','net_income','parent_net_income'},'balance':{'total_assets','total_liabilities','total_equity'},'cashflow':{'operating_cash_flow','investing_cash_flow','financing_cash_flow'}}[stmt]
 if b!='instant' or stmt=='balance':
  if (missing:=need-ms):diagnostics.append((date,stmt,b,sorted(missing)))
print(len(rows));print(*diagnostics,sep='\n')
(ROOT/'extraction_diagnostics.json').write_text(json.dumps({'facts':len(rows),'problems':diagnostics},ensure_ascii=False,indent=2))
