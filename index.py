import requests,pandas as pd
r=requests.get('https://web.ifzq.gtimg.cn/appstock/app/fqkline/get?param=sh000300,month,2018-03-01,2025-12-31,200,qfq').json()['data']['sh000300']
x=pd.DataFrame(r.get('month',r.get('qfqmonth')))
print(x.iloc[[0,-1],:3]);x.set_index(0)[2].to_csv('index.csv')
