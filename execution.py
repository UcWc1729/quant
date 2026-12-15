import pandas as pd,numpy as np
h=pd.read_csv('H.csv',dtype={'id':str})
q=pd.read_csv('liq.csv.gz',dtype={'id':str}).sort_values(['id','date'])
q['val']=q.close*q.lots*100
q['adv']=q.groupby('id').val.transform(lambda a:a.shift().rolling(20).mean())
q=q.set_index(['date','id'])
d=pd.read_csv('daily.csv.gz',index_col=0)
r=pd.read_csv('R.csv',index_col=0)
logs=[];curves={};orders=[]
for key in ['M','NC','G']:
 base=h[h.model==key]
 names=sorted(set(base.id))
 daily=d[names].fillna(0)
 month=[]
 for end in r.index:
  g=base[base.end==end].set_index('id')
  date=h[h.end==end].buy.iloc[0]
  w=pd.Series(1/max(1,len(g)),index=g.index).reindex(names,fill_value=0).values
  bars=q.loc[date].reindex(names)
  amt=bars.adv.fillna(0).values
  move=daily.loc[date].values
  unavail=~(bars.lots>0).values
  flat=(bars.high==bars.low).values
  path=(1+daily.loc[(daily.index>date)&(daily.index<=end)]).cumprod()
  assert np.allclose(path.iloc[-1].reindex(g.index),1+g.ret)
  month.append((end,date,w,amt,unavail,flat,move,path))
 for size in [-1,0,100,300,1000]:
  label=key+str(size)
  prev=np.zeros(len(names));wealth=1.;curve=[]
  for end,date,w,amt,unavail,flat,move,path in month:
   trade=w-prev
   blocked=unavail|(flat&(move*np.sign(trade)>=.045))
   if size==-1:
    for j in np.where(abs(trade)>1e-8)[0]:
     orders.append([key,date,names[j],trade[j],amt[j],blocked[j],amt[j]*.01/abs(trade[j])])
    take=trade
   else:
    cap=amt*.01/(size*1e4*wealth) if size else np.ones(len(names))
    take=np.where(blocked,0,np.clip(trade,-cap,cap))
    pos=take.clip(0)
    if pos.sum()>0:take=take.clip(max=0)+pos*min(1,max(0,1-prev.sum()-take.clip(max=0).sum())/pos.sum())
   held=prev+take
   assert held.min()>-1e-9 and held.sum()<1.0000001
   cost=abs(take).sum()*.001
   value=1+(path.values-1)@held
   curve.append(pd.Series(wealth*(1-cost)*value,index=path.index))
   logs.append([label,end,wealth,cost,1-held.sum(),abs(trade-take).sum(),(1-cost)*value[-1]-1])
   wealth=curve[-1].iloc[-1]
   prev=held*path.values[-1]/value[-1]
  curves[label]=pd.concat(curve)
  if size==-1:assert np.allclose(curves[label].loc[r.index],(1+r[key]).cumprod())
curves=pd.DataFrame(curves)
logs=pd.DataFrame(logs,columns='key end start fee cash missed ret'.split())
orders=pd.DataFrame(orders,columns='model date id change adv blocked capacity'.split())
for k,v in curves.items():
 a=logs[logs.key==k];print(k,*np.round([v.iloc[-1]**(12/93)-1,(v/v.cummax().clip(lower=1)-1).min(),a.cash.mean(),a.missed.mean()],4))
for k,g in orders.groupby('model'):
 print(k,len(g),g.blocked.sum(),(g.capacity<1e7).sum(),g.groupby('date').capacity.min().quantile([.1,.5,.9]).values/1e4)
for k in ['curves','logs','orders']:globals()[k].to_csv(k+'.csv')
