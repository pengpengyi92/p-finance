import urllib.request,urllib.parse,json,datetime,re,concurrent.futures,pathlib,subprocess
ROOT=pathlib.Path(__file__).parent
CACHE=ROOT/'private_cache'
def get(url):
 return urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0','Referer':'https://www1.hkexnews.hk/search/titlesearch.xhtml?lang=en'}),timeout=60).read()
idx={}
for title in ['ANNUAL REPORT','INTERIM REPORT']:
 p=dict(lang='EN',category='0',market='SEHK',searchType='1',documentType='-1',t1code='-2',t2Gcode='-2',t2code='-2',stockId='1000194662',fromDate='20180901',toDate='20260531',title=title,rowRange='100',pageNo='1')
 endpoint='https://www1.hkexnews.hk/search/titleSearchServlet.do?'+urllib.parse.urlencode(p)
 for r in json.loads(json.loads(get(endpoint))['result']):
  m=re.fullmatch(r'(20\d{2})\s+(ANNUAL|INTERIM) REPORT',r['TITLE'].strip().upper())
  if not m: m=re.fullmatch(r'(ANNUAL|INTERIM) REPORT\s+(20\d{2})',r['TITLE'].strip().upper());m=(m[0],m[2],m[1]) if m else None
  if m and 2018<=int(m[1])<=2025:
   k=m[1]+('Q4' if m[2]=='ANNUAL' else 'Q2')+'_full'
   idx[k]={'source_url':'https://www1.hkexnews.hk'+r['FILE_LINK'],'disclosed_on':datetime.datetime.strptime(r['DATE_TIME'],'%d/%m/%Y %H:%M').date().isoformat(),'title':r['TITLE']}
print(idx,flush=True);(ROOT/'full_index.json').write_text(json.dumps(idx,indent=2))
def dl(kv):
 k,a=kv
 try:
  p=CACHE/(k+'.pdf');t=CACHE/(k+'.txt')
  if not p.exists():p.write_bytes(get(a['source_url']))
  if not t.exists():subprocess.run(['pdftotext','-layout',str(p),str(t)],timeout=70,check=True)
  print(k,p.stat().st_size,t.stat().st_size,flush=True)
 except Exception as e:print(k,e,flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:list(ex.map(dl,idx.items()))
