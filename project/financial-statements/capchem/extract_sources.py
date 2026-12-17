from pathlib import Path
import re, collections
from decimal import Decimal
PAGES={2017:([8,9],[10,11],[14,15]),2019:([89,90,91,92],[95,96,97,98],[100,101,102]),2021:([104,105,106,107],[109,110,111,112],[114,115,116]),2023:([10,11,12],[13,14],[17,18]),2025:([10,11,12],[13,14],[17,18])}
ST=('balance_sheet','income_statement','cash_flow_statement')
SOURCE_DIR=Path('.')
number=re.compile(r'(?<!\S)(?:\(?-?\d[\d,]*\.\d{2}\)?\.?|[-–—])(?=\s|$)')
def extract(y,stmt,pages):
 doc=SOURCE_DIR.joinpath(str(y)+'.txt').read_text().split('\f')
 section=''
 for p in pages:
  ls=doc[p-1].splitlines()
  if y in (2019,2021):
   start=next((i+1 for i,l in enumerate(ls) if re.search(r'\d、合并(?:资产负债表|利润表|现金流量表)',l)),0)
   ls=ls[start:]
   end=next((i for i,l in enumerate(ls) if re.search(r'\d、母公司|本期发生同一控制下企业合并',l)),len(ls))
   ls=ls[:end]
  pairs=[list(number.finditer(l)) for l in ls]
  ends=[(m[-2].end(),m[-1].end()) for m in pairs if len(m)==2 and all(x.group() not in '-–—' for x in m)]
  # Most data columns right-align. Different pages use different widths.
  if not ends: continue
  e1,e2=[collections.Counter(e[j] for e in ends).most_common(1)[0][0] for j in [0,1]]
  prev=''
  for l,m in zip(ls,pairs):
   raw=l.strip()
   norm=re.sub(r'\s+','',raw)
   if stmt=='balance_sheet':
    if norm in ('流动资产','流动资产：'): section='current_assets'
    if norm in ('非流动资产','非流动资产：'): section='noncurrent_assets'
    if norm in ('流动负债','流动负债：'): section='current_liabilities'
    if norm in ('非流动负债','非流动负债：'): section='noncurrent_liabilities'
    if norm in ('股东权益','股东权益：','所有者权益','所有者权益：'): section='equity'
   elif stmt=='income_statement': section='income'
   else:
    if re.match(r'一、经营活动',norm): section='operating'
    elif re.match(r'二、投资活动',norm): section='investing'
    elif re.match(r'三、筹资活动',norm): section='financing'
    elif re.match(r'四、汇率变动',norm): section='cash_reconciliation'
   if not m:
    if raw: prev=raw
    continue
   if len(m)>2: raise ValueError((y,p,l))
   label=l[:m[0].start()].strip()
   label=re.sub(r'\s+\d+$','',label).strip()
   if not label: label=prev
   if label in ('计入当期损益的金融资产','收回的现金净额','长期资产所支付的现金','现金净额','的现金','现金','额','后净额','净额','总额','利、利润','利润','投资收益','支付的现金') or label.startswith('长期资产支付'):
    if prev: label=prev+label
   label=re.sub(r'\s+','',label)
   vals=[None,None]
   for i,a in enumerate(m):
    j=i if len(m)==2 else int(abs(a.end()-e2)<abs(a.end()-e1))
    vals[j]='0.00' if a.group() in '-–—' else a.group().rstrip('.').replace(',','').replace('(','-').replace(')','')
   # all blank captions not facts; dash is disclosed zero
   yield (p,section,label,*vals)
   prev=''
if __name__=='__main__':
 for y,groups in PAGES.items():
  for stmt,pages in zip(ST,groups):
   print('\n',y,stmt)
   for row in extract(y,stmt,pages):
    print('|'.join('' if x is None else str(x) for x in row))
