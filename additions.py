import pandas as pd,requests,concurrent.futures as cf,time
def get(pair):
 y,p=pair
 for i in range(4):
  try:
   r=requests.get('https://datacenter-web.eastmoney.com/api/data/v1/get',params=dict(reportName='RPT_F10_FINANCE_GBALANCE',filter=f"(REPORT_DATE='{y}-12-31')(SECURITY_TYPE_CODE=\"058001001\")",columns='SECURITY_CODE,REPORT_DATE,NOTICE_DATE,UPDATE_DATE,TOTAL_CURRENT_ASSETS,TOTAL_LIABILITIES,MONETARYFUNDS,MINORITY_EQUITY,TOTAL_ASSETS,ACCOUNTS_RECE,INVENTORY',sortColumns='SECURITY_CODE',sortTypes='1',pageSize=500,pageNumber=p),timeout=30).json()
   assert r.get('result') and r['result']['data'],str(r)[:150]
   x=pd.DataFrame(r['result']['data']);return x,r['result']['pages']
  except Exception as e: print(str(e)[:140]);time.sleep(1)
 raise ValueError(y)
with cf.ThreadPoolExecutor(5) as e:
 first=list(e.map(get,[(y,1) for y in range(2016,2025)]))
 more=list(e.map(get,[(y,p) for y,(_,n) in enumerate(first,2016) for p in range(2,n+1)]))
 pd.concat(v for v,n in first+more).to_csv('extended.csv.gz',index=False)


