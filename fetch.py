import requests,concurrent.futures as cf,pandas as pd,os,time
from pathlib import Path
def get(day):
 f=Path('raw')/(day+'.csv.gz')
 if f.exists():return
 for i in range(4):
  try:
   r=requests.get('https://datacenter-web.eastmoney.com/api/data/v1/get',params=dict(reportName='RPT_VALUEANALYSIS_DET',columns=('SECURITY_CODE,CHANGE_RATE,PB_MRQ,PE_TTM,BOARD_NAME,TOTAL_MARKET_CAP,PCF_OCF_TTM' if day[8:] >= '24' or day=='2020-01-22' else 'SECURITY_CODE,CHANGE_RATE'),filter=f"(TRADE_DATE='{day}')",pageSize=7000),timeout=15).json()
   if r.get('code')==9201:return
   assert r['result']['pages']==1,r
   x=pd.DataFrame(r['result']['data']);x.to_csv(f,index=False);return
  except Exception as err:
   if i==3:print(day,str(err)[:120])
   time.sleep(i+1)
if __name__=='__main__':
 Path('raw').mkdir(exist_ok=True)
 with cf.ThreadPoolExecutor(5) as e:list(e.map(get,pd.bdate_range('2017-01-01','2025-12-31',freq='BMS').strftime('%Y-%m-%d')))


