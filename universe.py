import baostock as b,socket,pandas as pd
socket.setdefaulttimeout(90)
assert b.login().error_code=='0'
a=b.query_stock_basic()
rows=[]
while a.next():rows.append(a.get_row_data())
x=pd.DataFrame(rows,columns=a.fields)
print(len(x),a.error_code,a.error_msg);x.to_csv('partial.csv',index=False)
assert len(x)>6000 and a.error_code=='0'
x.to_csv('universe.csv',index=False)
b.logout()


