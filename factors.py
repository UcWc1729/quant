import pandas as pd,numpy as np,statsmodels.api as sm,os
from pathlib import Path
os.chdir(Path(__file__).parent)
def read(k):return pd.read_csv(k+'.csv.gz',dtype={'SECURITY_CODE':str},low_memory=False).rename(columns={'SECURITY_CODE':'id'})
x=read('panel').iloc[:,:13]
x['year']=x.signal.str[:4].astype(int)-1-(x.signal.str[5:7].astype(int)<5)
f=read('extended').merge(read('cash'),on=['id','REPORT_DATE'],suffixes=('','_c'),validate='1:1')
f['year']=f.REPORT_DATE.str[:4].astype(int)
f=f[(f.TOTAL_ASSETS>0)&f.NOTICE_DATE.notna()&f.NOTICE_DATE_c.notna()].copy()
f['pub']=f[['NOTICE_DATE','NOTICE_DATE_c']].max(axis=1).str[:10]
f['cf']=f.NETCASH_OPERATE/f.TOTAL_ASSETS
prior=f[['id','year','pub','cf']].copy();prior.year+=1
g=x.merge(f,on=['id','year']).merge(prior,on=['id','year'],suffixes=('','_old'))
g=g[(g.pub<g.signal)&(g.pub_old<g.signal)&(g.TOTAL_MARKET_CAP>0)].copy()
g['V']=(g.TOTAL_CURRENT_ASSETS-g.TOTAL_LIABILITIES)/g.TOTAL_MARKET_CAP
g['Q']=1-g.TOTAL_LIABILITIES/g.TOTAL_ASSETS
g['C']=1/g.PCF_OCF_TTM.replace(0,np.nan)
g['Improve']=g.cf-g.cf_old
import sys
wide='--wide' in sys.argv
prefix='wide_' if wide else 'factor_'
r=x.pivot(index='end',columns='id',values='ret')
lr=np.log1p(r)
# t is holding month. t-1 ends AFTER the signal. Exclude it.
for name,y in [('Mom',lr.shift(3).rolling(11).sum()),('Rev',-r.shift(2)),('LowVol',-r.shift(2).rolling(12).std())]:
 g[name]=y.stack().reindex(pd.MultiIndex.from_frame(g[['end','id']])).values
factors=['Improve','Mom','Rev','LowVol']
if wide:factors=['Improve']
g=g.dropna(subset=factors+['V','Q','BOARD_NAME']).copy()
prev={};logs=[];stocks=[]
for date,v in g.groupby('end'):
 v=v.set_index('id').sort_index()
 p=v[['V','Q','C']+factors].rank(pct=True).fillna(.5)
 v['Base']=p[['V','Q','C']].sum(axis=1)
 for k in factors:v['plus'+k]=v.Base+p[k]
 v['All']=v.Base+p[factors].sum(axis=1)
 pool=v.nlargest(len(v)//10,'V')
 base=pool.nlargest(30,'Base')
 for k in ['Base']+factors+([] if wide else ['All']):
  s=pool.sort_values(k if k in ['Base','All'] else 'plus'+k,ascending=False,kind='stable')
  fix=s[s.groupby('BOARD_NAME').cumcount()<s.BOARD_NAME.map(base.BOARD_NAME.value_counts()).fillna(0)]
  for label,t in [(k,s.head(30)),(k+'_fixed',fix)]:
   if label=='Base_fixed':continue
   assert len(t)==30
   w=pd.Series(1/30,index=t.index)
   q=w.sub(prev.get(label,pd.Series(dtype=float)),fill_value=0).abs().sum()
   ret=t.ret.mean();prev[label]=w*(1+t.ret)/(1+ret)
   logs.append([date,label,len(v),q,ret,(1+ret)*(1-.001*q)-1])
   stocks.append(t.reset_index()[['id','signal','end','BOARD_NAME','ret']].assign(model=label))
a=pd.DataFrame(logs,columns='end model n turn gross net'.split())
a.to_csv(prefix+'months.csv',index=False)
pd.concat(stocks).to_csv(prefix+'stocks.csv',index=False)
def ann(y):return (1+y).prod()**(12/len(y))-1
out=[]
for k,z in a.groupby('model',sort=False):
 y=z.set_index('end').net;v=(1+y).cumprod()
 b=a[a.model=='Base'].set_index('end').net
 diff=y-b
 t=sm.OLS(diff,np.ones(len(diff))).fit(cov_type='HAC',cov_kwds={'maxlags':3}).tvalues.iloc[0] if k!='Base' else np.nan
 out.append([k,ann(y),ann(y[y.index<'2023']),ann(y[y.index>='2023']),(v/v.cummax().clip(lower=1)-1).min(),z.turn.mean(),ann((1+z.gross)*(1-.003*z.turn)-1),t])
o=pd.DataFrame(out,columns='model annual early late dd turnover fee30 t'.split())
o.to_csv(prefix+'summary.csv',index=False)
print(y.index[[0,-1]],len(y),o.round(4).to_string(index=False))
