import csv,json,re,pathlib,collections,datetime
base=pathlib.Path(__file__).parent
src=json.load(open(base/'sources.json')); cf_src=json.load(open(base/'full_sources.json')); dates=json.load(open(base/'dates.json'))
rows=[]
def period(k):
    return k[:4]+['-03-31','-06-30','-09-30','-12-31'][int(k[-1])-1]
def add(k,s,m,v,pt,source=None,disclosed=None):
    assert isinstance(v,(float,int))
    rows.append(dict(ticker='0700.HK',company='Tencent Holdings',industry='Technology',period_end=period(k),statement=s,metric=m,value=v,currency='CNY',unit='million',period_type=pt,source_url=source or src[k],disclosed_on=disclosed or dates[k]))
NUM=re.compile(r'^(?:[()−–-]?\d[\d,]*(?:\.\d+)?\)?|[−–-])$')
def num(s):
    s=s.strip().replace(',','').replace('−','-').replace('–','-')
    if s=='-':return 0
    if s.startswith('('):s='-'+s[1:-1]
    return float(s) if '.' in s else int(s)
def parts(l):
    a=[x.rstrip('*') for x in re.split(r'\s{2,}',l.strip())]
    b=[]
    while a and NUM.fullmatch(a[-1]):
        b.insert(0,num(a.pop()))
    return ' '.join(a).strip(),b
im={
 'revenues':'revenue','revenue':'revenue','cost of revenues':'cost_of_revenue','gross profit':'gross_profit',
 'interest income':'interest_income','selling and marketing expenses':'selling_expense','general and administrative expenses':'administrative_expense',
 'operating profit':'operating_profit','finance costs, net':'finance_expense','finance costs':'finance_expense',
 'profit before income tax':'profit_before_tax','income tax expense':'income_tax_expense','profit for the period':'net_income',
 'profit for the year':'net_income','equity holders of the company':'parent_net_income','non-controlling interests':'noncontrolling_net_income',
 'vas':'vas_revenue','value-added services':'vas_revenue','online advertising':'advertising_revenue','marketing services':'marketing_services_revenue','fintech and business services':'fintech_business_revenue','others':'other_revenue',
}
bm={
 'total assets':'total_assets','total equity':'total_equity','total liabilities':'total_liabilities',
 'inventories':'inventory','accounts receivable':'accounts_receivable','accounts payable':'accounts_payable',
 'cash and cash equivalents':'cash_and_equivalents','retained earnings':'retained_earnings','non-controlling interests':'noncontrolling_equity',
 'fixed assets':'fixed_assets','intangible assets':'intangible_assets','goodwill':'goodwill',
}
def head(s,h):
    return re.search(r'(?im)^\s*(?:CONDENSED )?CONSOLIDATED '+h+r'\s*$',s)
def slug(x):
    return re.sub('[^a-z0-9]+','_',x.lower()).strip('_')
for k in sorted(src):
    s=(base/'raw'/f'{k}.txt').read_text()
    ii=head(s,'INCOME STATEMENT'); bi=head(s,'STATEMENT OF FINANCIAL POSITION')
    # Only first primary IS page; wrapped lines joined before their values.
    section=s[ii.end():bi.start()] if bi.start()>ii.end() else s[ii.end():]
    section=section.split('\f')[0]
    d={}; pending=''; cols=2 if k in ('2020Q1','2021Q1') else 4
    for l in section.splitlines():
        name,vals=parts(l)
        if len(vals)<cols:
            pending=name if name else ''
            continue
        nm=name.lower()
        if pending and not name.lower() in im and not nm.startswith('other gain') and not nm.startswith('share of'):
            nm=(pending+' '+name).lower()
        pending=''
        metric=im.get(nm)
        if nm.startswith('other gain') or nm.startswith('other loss'):metric='other_gains_net'
        if nm.startswith('share of ') and ('associates' in nm or 'joint ventures' in nm):metric='share_of_associate_profit'
        if nm.startswith('net gains') or nm.startswith('net losses'):metric='net_investment_gains'
        if metric and metric not in d:d[metric]=vals[-cols:]
    if 'revenue' not in d and k=='2022Q3':
        # Explicit printed revenue subtotal after segment lines, identify by reconciliation with gross profit/cost.
        for l in section.splitlines():
            n,v=parts(l)
            if len(v)>=4 and all(v[-4+i]==d['gross_profit'][i]-d['cost_of_revenue'][i] for i in range(4)):
                d['revenue']=v[-4:]
                break
    for m,v in d.items():
        add(k,'income',m,v[0],'quarter')
        if k[-1]=='4':add(k,'income',m,v[2],'annual')
    bsection=s[bi.end():]
    # capture until Total liabilities incl final audit totals.
    group=''; found=set()
    for l in bsection.splitlines():
        n,v=parts(l); nm=n.lower()
        if nm=='comprehensive income':nm='financial assets at fair value through other comprehensive income'
        if nm=='share holders':nm='share capital'
        if nm=='lease liabilitiess':nm='lease liabilities'
        nm=re.sub(r'\s+\d+\([a-z]\)$','',nm)
        if nm in ('non-current assets','current assets','non-current liabilities','current liabilities'):
            group=slug(nm); continue
        if nm.startswith('equity attributable'):group='parent_equity';continue
        if nm=='equity':group='equity';continue
        if nm=='liabilities':group='';continue
        if len(v)<2:continue
        m=bm.get(nm)
        if not n and group in ('non_current_assets','current_assets','non_current_liabilities','current_liabilities','parent_equity'):
            m='total_'+group
        if not m and group and n and not n.startswith('Page') and not re.search(r'(31 |30 |RMB|Note|Audited|Unaudited)',n):
            m=group+'_'+slug(nm)
        if m and m not in found:
            add(k,'balance',m,v[-2],'instant');found.add(m)
        if nm=='total liabilities':break
    # condensed cashflow; comparative if current original absent; flag source date 
    fkey=k if k in cf_src else str(int(k[:4])+1)+k[4:]
    c=(base/'full_raw'/f'{fkey}.txt').read_text()
    ch=head(c,'STATEMENT OF CASH FLOWS')
    csection=c[ch.end():].split('\f')[0]
    dcf={};pending=''
    for l in csection.splitlines():
        n,v=parts(l)
        if len(v)<2:
            pending=n
            continue
        nm=(pending+' '+n).strip().lower() if pending.lower().startswith(('net cash','net increase','net decrease','net (decrease)','net (increase)','cash and cash')) else n.lower()
        pending=''
        m=None
        if nm.startswith('net cash flows'):
            for term,metric in [('operating','operating_cash_flow'),('investing','investing_cash_flow'),('financing','financing_cash_flow')]:
                if term in nm:m=metric
        if nm.startswith(('net increase','net decrease','net (decrease)','net (increase)')) and 'cash and cash equivalents' in nm:m='net_change_cash'
        if nm.startswith('cash and cash equivalents at beginning'):m='cash_beginning_of_period'
        if nm.startswith('cash and cash equivalents at end'):m='cash_end_of_period'
        if nm.startswith('exchange') and 'cash and cash equivalents' in nm:m='cash_fx_effect'
        if m:dcf[m]=v[-2 if fkey==k else -1]
    for m,v in dcf.items():
        add(k,'cashflow',m,v,'annual' if k[-1]=='4' else 'ytd',cf_src[fkey],dates[fkey])
    # Supplemental disclosed non-IFRS facts; additions are distinct from cash paid.
    for l in s.splitlines():
        n,v=parts(l)
        metric={'Capital expenditures (d)':'reported_capital_expenditure','EBITDA (a)':'reported_ebitda','Adjusted EBITDA (a)':'reported_adjusted_ebitda'}.get(n)
        if metric and v:
            add(k,'cashflow' if 'capital' in metric else 'income',metric,v[0],'quarter')
            if k[-1]=='4':add(k,'cashflow' if 'capital' in metric else 'income',metric,v[-2],'annual')
    # MD&A cash payments: in millions or rounded billions, explicitly quarter-specific.
    text=c if k in cf_src else s
    su=cf_src[k] if k in cf_src else src[k]
    match=re.search(r'payments\s+for\s+capital expenditures?\s+of\s+RMB\s*([0-9,.]+)\s+(million|billion)',text,re.I)
    if match:
        amount=float(match[1].replace(',',''))*(1000 if match[2]=='billion' else 1)
        add(k,'cashflow','capex_cash_paid',amount,'quarter',su)
    # For cash-flow measures explicitly reported for the quarter.
    pat=r'free cash flow(?:\s+for the (?:first|second|third|fourth) quarter of \d{4})?\s*\*?\s*(?:\(\d+\))?\s*(?:of|was)\s+RMB\s*([0-9,.]+)\s+(million|billion)'
    matches=list(re.finditer(pat,text,re.I))
    if not matches:matches=list(re.finditer(pat,s,re.I));su=src[k]
    if matches:
        # Statutory filing MD&A quarterly discussion gives unambiguous quarter amount; PR for two unavailable Q1s.
        match=matches[-1] if len(matches)>1 else matches[0]
        amount=float(match[1].replace(',',''))*(1000 if match[2]=='billion' else 1)
        add(k,'cashflow','reported_free_cash_flow',amount,'quarter',su)
out=base/'tencent_financial_facts.csv'
with open(out,'w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print('Rows',len(rows))
by=collections.defaultdict(dict)
for r in rows:
    if r['period_type'] in ('quarter','instant','ytd') or r['period_type']=='annual' and r['statement']=='cashflow':
        by[r['period_end']][r['metric']]=r['value']
for date,d in sorted(by.items()):
    must=('revenue','cost_of_revenue','gross_profit','operating_profit','profit_before_tax','income_tax_expense','net_income','parent_net_income','total_assets','total_liabilities','total_equity','operating_cash_flow','investing_cash_flow','financing_cash_flow','net_change_cash')
    miss=set(must)-set(d)
    errors=[]
    for a,b,c in [('gross_profit','revenue','cost_of_revenue'),('net_income','profit_before_tax','income_tax_expense'),('total_assets','total_liabilities','total_equity')]:
        if all(m in d for m in (a,b,c)) and d[a]!=d[b]+d[c]:errors.append((a,d[a],d[b]+d[c]))
    if all(m in d for m in ('operating_cash_flow','investing_cash_flow','financing_cash_flow','net_change_cash')) and d['operating_cash_flow']+d['investing_cash_flow']+d['financing_cash_flow']!=d['net_change_cash']:errors.append(('cashflow totals',d['net_change_cash'],d['operating_cash_flow']+d['investing_cash_flow']+d['financing_cash_flow']))
    if miss or errors: print(date,'missing',sorted(miss),'errors',errors)
