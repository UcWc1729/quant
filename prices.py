import pandas as pd,requests,concurrent.futures as cf,time
from pathlib import Path
H=pd.read_csv('H.csv',dtype={'id':str})
jobs=set((i,2018+2*((int(d[:4])-2018)//2)) for i,d in H[H.model.isin(['G','M','NC'])][['id','buy']].values)
def grab(job):
 i,y=job;k=('sh' if i[0]=='6' else 'sz')+i
 f=Path('ticks')/(k+str(y)+'.csv.gz')
 if f.exists():return
 for t in range(3):
  try:
   z=requests.get(f'https://web.ifzq.gtimg.cn/appstock/app/fqkline/get?param={k},day,{y-1}-11-01,{y+2}-02-01,640,',timeout=14).json()['data'][k]['day']
   assert len(z)
   a=pd.DataFrame([v[:6] for v in z],columns='date open close high low lots'.split());a['id']=i;a.to_csv(f,index=False);return
  except Exception as e:
   if t==2:print(job,str(e)[:80])
   time.sleep(2)
Path('ticks').mkdir(exist_ok=True)
print(len(jobs))
with cf.ThreadPoolExecutor(5) as e:list(e.map(grab,sorted(jobs)))
pd.concat(pd.read_csv(f,dtype={'id':str}) for f in sorted(Path('ticks').glob('*.gz'))).drop_duplicates(['id','date']).to_csv('liq.csv.gz',index=False)
