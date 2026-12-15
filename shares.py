import requests,pandas as pd,concurrent.futures as cf,time
u=pd.read_csv('universe.csv');codes=list(u.loc[(u.type==1)&(u.outDate>='2018-03-29')&(u.outDate<='2025-12-31'),'code'].str[3:])
def get(codes):
 fil='(SECURITY_CODE in ('+','.join('"'+k+'"' for k in codes)+'))'
 data=[]
 for p in range(1,12):
  for i in range(4):
   try:
    r=requests.get('https://datacenter-web.eastmoney.com/api/data/v1/get',params=dict(reportName='RPT_F10_EH_EQUITY',filter=fil,columns='SECURITY_CODE,END_DATE,TOTAL_SHARES',sortColumns='SECURITY_CODE,END_DATE',sortTypes='1,1',pageSize=500,pageNumber=p),timeout=12).json()
    assert r.get('result'),str(r)[:120]
    data.extend(r['result']['data']);break
   except Exception as e:
    if i==3:raise
    time.sleep(1)
  if p==r['result']['pages']:break
 return pd.DataFrame(data)
with cf.ThreadPoolExecutor(4) as e:
 x=pd.concat(e.map(get,[codes[i:i+12] for i in range(0,len(codes),12)]));print(x.shape,x.SECURITY_CODE.nunique(),x.head());x.to_csv('shares.csv.gz',index=False)
