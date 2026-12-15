import pandas as pd,time,socket,baostock as b
from pathlib import Path
socket.setdefaulttimeout(14)
u=pd.read_csv('universe.csv')
u=u[(u.type==1)&(u.outDate>='2018-03-29')&(u.outDate<='2025-12-31')]
Path('exit').mkdir(exist_ok=True)
def collect():
 assert b.login().error_code=='0'
 for code in u.code:
  f=Path('exit')/(code+'.csv.gz')
  if f.exists():continue
  a=b.query_history_k_data_plus(code,'date,code,close,amount,volume,tradestatus,pctChg,isST,pbMRQ,peTTM,pcfNcfTTM',start_date='2018-03-01',end_date='2025-12-31',adjustflag='3')
  rows=[]
  while a.next():rows.append(a.get_row_data())
  if a.error_code!='0':print(code,a.error_code);return
  pd.DataFrame(rows,columns=a.fields).to_csv(f,index=False)
 b.logout()
for j in range(16):
 try:collect()
 except Exception as e:print(str(e)[:90])
 if len(list(Path('exit').glob('*.gz')))==len(u):break
 time.sleep(2)
pd.concat(pd.read_csv(f) for f in sorted(Path('exit').glob('*.gz'))).to_csv('exit.csv.gz',index=False)
