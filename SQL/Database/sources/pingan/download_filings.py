import urllib.request,urllib.parse,json,re,datetime,pathlib,concurrent.futures,subprocess,time
from zoneinfo import ZoneInfo
ROOT=pathlib.Path(__file__).parent
CACHE=ROOT/'private_cache';CACHE.mkdir(exist_ok=True)
headers={'User-Agent':'Mozilla/5.0','Referer':'https://www.cninfo.com.cn/'}
def get(url,data=None):
 for k in range(3):
  try:
   with urllib.request.urlopen(urllib.request.Request(url,data,headers),timeout=45) as r:return r.read()
  except Exception as e:
   if k==2:raise
   time.sleep(k+1)
cats={'Q1':'category_yjdbg_szsh','Q2':'category_bndbg_szsh','Q3':'category_sjdbg_szsh','Q4':'category_ndbg_szsh'}
def cat(x):
 q,category=x
 p=dict(pageNum='1',pageSize='60',column='szse',tabName='fulltext',plate='',stock='000001,gssz0000001',searchkey='',secid='',category=category+';',trade='',seDate='2016-01-01~2026-05-31',sortName='',sortType='',isHLtitle='true')
 d=json.loads(get('https://www.cninfo.com.cn/new/hisAnnouncement/query',urllib.parse.urlencode(p).encode()))
 results=[]
 for a in d.get('announcements',[]):
  title=re.sub('<[^>]+>','',a['announcementTitle'])
  m=re.search(r'(20\d{2})\s*年', title)
  if not m or any(k in title for k in ['摘要','英文','取消','说明','更正公告','修订说明','修订公告','关于']):continue
  yr=int(m[1])
  if 2016<=yr<=2025:
   results.append(dict(quarter=q,year=yr,title=title,source_url='https://static.cninfo.com.cn/'+a['adjunctUrl'],disclosed_on=a['adjunctUrl'].split('/')[1],announcement_id=a['announcementId']))
 return results
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
 all_=sum(ex.map(cat,cats.items()),[])
uniq={}
for a in all_:
 key=f"{a['year']}{a['quarter']}"
 if key not in uniq or ('全文' in a['title'] and '全文' not in uniq[key]['title']):uniq[key]=a
print('Filings',len(uniq), sorted(uniq),flush=True)
(ROOT/'filing_index.json').write_text(json.dumps(uniq,ensure_ascii=False,indent=2))
def dl(item):
 key,a=item
 f=CACHE/(key+'.pdf'); t=CACHE/(key+'.txt')
 try:
  if not f.exists(): f.write_bytes(get(a['source_url']))
  if not t.exists():subprocess.run(['pdftotext','-layout',str(f),str(t)],check=True,timeout=40)
  print(key,len(f.read_bytes()),len(t.read_bytes()),flush=True)
 except Exception as e: print('error',key,str(e),flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
 list(ex.map(dl,uniq.items()))
