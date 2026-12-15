import baostock as b,pandas as pd,socket
socket.setdefaulttimeout(12)
assert b.login().error_code=='0'
a=b.query_history_k_data_plus('sh.600325','date,close,volume,amount',start_date='2025-11-01',end_date='2025-11-30',adjustflag='3').get_data()
q=pd.read_csv('liq.csv.gz'); t=q[q.id==600325].merge(a,on='date')
print(len(t),(100*t.lots/t.volume.astype(float)).describe())
t.to_csv('unitcheck.csv',index=False)
b.logout()
