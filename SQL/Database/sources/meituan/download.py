import urllib.request,re,json,subprocess,pathlib,concurrent.futures,time
ROOT=pathlib.Path(__file__).parent;CACHE=ROOT/'private_cache';CACHE.mkdir(exist_ok=True)
URL='https://www.meituan.com/en-US/investor/results'
def get(u):
 for k in range(3):
  try:
   return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=50).read()
  except Exception:
   if k==2:raise
   time.sleep(k+1)
import urllib.parse,datetime
p=dict(lang='EN',category='0',market='SEHK',searchType='1',documentType='-1',t1code='-2',t2Gcode='-2',t2code='-2',stockId='1000194662',fromDate='20180901',toDate='20260430',title='ANNOUNCEMENT OF THE RESULTS',rowRange='100',pageNo='1')
endpoint='https://www1.hkexnews.hk/search/titleSearchServlet.do?'+urllib.parse.urlencode(p)
data=json.loads(json.loads(get(endpoint))['result'])
index={}
for z in data:
 m=re.search(r'(MARCH 31|JUNE 30|SEPTEMBER 30|DECEMBER 31), (20\d\d)',z['TITLE'])
 if m and 2018<=int(m[2])<=2025:
  q=['MARCH 31','JUNE 30','SEPTEMBER 30','DECEMBER 31'].index(m[1])+1
  index[m[2]+'Q'+str(q)]={'source_url':'https://www1.hkexnews.hk'+z['FILE_LINK'],'disclosed_on':datetime.datetime.strptime(z['DATE_TIME'],'%d/%m/%Y %H:%M').date().isoformat(),'title':z['TITLE'],'index_url':URL}
index['prospectus']={'source_url':'https://www1.hkexnews.hk/listedco/listconews/sehk/2018/0907/ltn20180907011.pdf','disclosed_on':'2018-09-07','title':'IPO prospectus accountants report'}
(ROOT/'filing_index.json').write_text(json.dumps(index,indent=2));print(len(index),flush=True)
def dl(it):
 k,v=it
 try:
  p=CACHE/(k+'.pdf');t=CACHE/(k+'.txt')
  if not p.exists():p.write_bytes(get(v['source_url']))
  if not t.exists():subprocess.run(['pdftotext','-layout',str(p),str(t)],check=True,timeout=40)
  print(k,p.stat().st_size,t.stat().st_size,flush=True)
 except Exception as e:print(k,e,flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:list(ex.map(dl,index.items()))
