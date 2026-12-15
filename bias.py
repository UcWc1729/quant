from pathlib import Path
import pandas as pd,numpy as np
u=pd.read_csv('universe.csv')
u=u[(u.type==1)&(u.outDate>='2018-03-29')&(u.outDate<='2025-12-31')].set_index('code')
# Raw rows are archived separately from the reconstructed cross-section.
if not Path('exit.csv.gz').exists() or Path('exit').exists():
 files=sorted(Path('exit').glob('*.csv.gz'))
 data=pd.concat(pd.read_csv(f) for f in files)
 if len(files)==len(u):data.to_csv('exit.csv.gz',index=False)
else:data=pd.read_csv('exit.csv.gz')
assert set(u.index)==set(data.code) and not data.duplicated(['code','date']).any()
print(len(u),len(data),data.code.nunique())
def frame(k):
 return pd.read_csv(k+'.csv.gz',dtype={'SECURITY_CODE':str},low_memory=False).rename(columns={'SECURITY_CODE':'id'})
x=frame('panel')[['id','buy','signal','end','TOTAL_MARKET_CAP','ret']]
assert not set(x.id)&set(u.index.str[3:])
bs=frame('extended')
bs=bs.merge(frame('cash')[['id','REPORT_DATE','NOTICE_DATE','NETCASH_OPERATE']].rename(columns={'NOTICE_DATE':'noticeC'}),on=['id','REPORT_DATE'],validate='1:1')
bs['year']=bs.REPORT_DATE.str[:4].astype(int)
out=[]
for signal,buy,end in x[['signal','buy','end']].drop_duplicates().values:
 a=data[data.date==signal].set_index('code')
 a=a[(a.pbMRQ>0)&(a.close>0)&(a.tradestatus==1)&(a.volume>0)]
 g=data[(data.date>buy)&(data.date<=end)]
 val=(1+g.pctChg.fillna(0)/100).groupby(g.code).prod()
 a['ret']=val.reindex(a.index).fillna(1)-1
 a['id']=a.index.str[3:]
 a['signal']=signal;a['buy']=buy;a['end']=end
 a['terminal']=u.loc[a.index,'outDate']<=end
 out.append(a[['id','signal','buy','end','close','ret','terminal','isST']])
y=pd.concat(out,ignore_index=True)
shares=frame('shares')
shares['asof']=pd.to_datetime(shares.END_DATE)
y['asof']=pd.to_datetime(y.signal)
y=pd.merge_asof(y.sort_values('asof'),shares.sort_values('asof'),by='id',on='asof',direction='backward')
print('matched shares',y.TOTAL_SHARES.notna().mean())
x['extra']=False;y['extra']=True
w=pd.concat([x,y],ignore_index=True)
w['year']=w.signal.str[:4].astype(int)-1-(w.signal.str[5:7].astype(int)<5)
w=w.merge(bs,on=['id','year'],validate='m:1')
w.loc[w.extra,'TOTAL_MARKET_CAP']=w.close*w.TOTAL_SHARES
w=w[(w.NOTICE_DATE.str[:10]<w.signal)&(w.noticeC.str[:10]<w.signal)&(w.TOTAL_MARKET_CAP>0)&(w.TOTAL_ASSETS>0)&w.TOTAL_CURRENT_ASSETS.notna()&w.TOTAL_LIABILITIES.notna()]
w['V']=(w.TOTAL_CURRENT_ASSETS-w.TOTAL_LIABILITIES)/w.TOTAL_MARKET_CAP
w['C']=w.NETCASH_OPERATE/w.TOTAL_MARKET_CAP
w['Q']=1-w.TOTAL_LIABILITIES/w.TOTAL_ASSETS
print('extra',w.extra.sum(),w[w.extra].id.nunique(),w[w.extra].V.describe())
w.loc[w.extra,['id','signal','end','V','C','Q','ret','terminal','isST']].to_csv('extra.csv',index=False)
log=[];prev={}
for date,g in w.groupby('end'):
 for option in ['base','add','noST','loss']:
  h=g if option in ('add','loss') else (g[~g.extra] if option=='base' else g[g.isST!=1])
  h=h.set_index('id').sort_index()
  h['score']=h[['V','C','Q']].rank(pct=True).fillna(.5).mean(axis=1)
  for key,t in [('G',h[h.V>=1.5]),('NC',h.nlargest(30,'V')),('M',h.nlargest(len(h)//10,'V').nlargest(30,'score'))]:
   z=(option,key)
   r=t.ret.copy()
   if option=='loss':r.loc[t.terminal==True]=-1
   weight=pd.Series(1/max(1,len(t)),index=t.index)
   cost=.001*weight.sub(prev.get(z,pd.Series(dtype=float)),fill_value=0).abs().sum()
   gross=(weight*r).sum()
   prev[z]=weight*(1+r)/(1+gross) if gross>-1 else weight*0
   log.append([date,option,key,len(t),t.extra.sum(),(t.terminal==True).sum(),(1+gross)*(1-cost)-1])
v=pd.DataFrame(log,columns='end option model n extra terminal ret'.split())
v.to_csv('bias.csv',index=False)
print(v.groupby(['option','model']).agg({'extra':'sum','terminal':'sum','ret':lambda y:(1+y).prod()**(12/len(y))-1}))

