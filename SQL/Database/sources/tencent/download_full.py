import json, urllib.request, subprocess, pathlib
from concurrent.futures import ThreadPoolExecutor
p=pathlib.Path('full_raw');p.mkdir(exist_ok=True)
sources=json.load(open('full_sources.json'))
def download(pair):
 k,u=pair
 try:
  f=p/(k+'.pdf'); t=p/(k+'.txt');
  if not f.exists():
   with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=35) as r: b=r.read()
   if not b.startswith(b'%PDF'): raise ValueError('not PDF')
   f.write_bytes(b)
  subprocess.run(['pdftotext','-layout',str(f),str(t)],check=True)
  print(k,t.stat().st_size,flush=True)
 except Exception as e: print(k,repr(e),flush=True)
with ThreadPoolExecutor(max_workers=8) as ex:list(ex.map(download,sources.items()))
