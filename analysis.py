import pandas as pd,numpy as np,os,statsmodels.api as sm
from pathlib import Path
os.chdir(Path(__file__).parent)
def load(f):return pd.read_csv(f+'.csv.gz',dtype={'SECURITY_CODE':str},low_memory=False).rename(columns={'SECURITY_CODE':'id'})
x=load('panel').iloc[:,:13];b=load('extended')
x['year']=x.signal.str[:4].astype(int)-1-(x.signal.str[5:7].astype(int)<5)
b['year']=b.REPORT_DATE.str[:4].astype(int)
z=x.merge(b,on=['id','year'],validate='m:1')
z=z[(z.NOTICE_DATE.str[:10]<z.signal)&(z.TOTAL_MARKET_CAP>0)&(z.TOTAL_ASSETS>0)&z.TOTAL_CURRENT_ASSETS.notna()&z.TOTAL_LIABILITIES.notna()].copy()
z['V']=(z.TOTAL_CURRENT_ASSETS-z.TOTAL_LIABILITIES)/z.TOTAL_MARKET_CAP
z['Q']=1-z.TOTAL_LIABILITIES/z.TOTAL_ASSETS
z['C']=1/z.PCF_OCF_TTM.replace(0,np.nan)
z['minor']=z.MINORITY_EQUITY.fillna(0).clip(lower=0)
z['Vn']=z.V-z.minor/z.TOTAL_MARKET_CAP
z['inv']=z.INVENTORY.fillna(0).clip(lower=0)
z['ar']=z.ACCOUNTS_RECE.fillna(0).clip(lower=0)
z['Va']=z.Vn-(.20*z.ar+.50*z.inv)/z.TOTAL_MARKET_CAP
z['buffer']=(z.TOTAL_CURRENT_ASSETS-z.TOTAL_LIABILITIES-z.TOTAL_MARKET_CAP)/z.TOTAL_CURRENT_ASSETS
z['S']=np.log(z.TOTAL_MARKET_CAP)
R=pd.read_csv('index.csv',index_col=0).iloc[:,0].pct_change().dropna().to_frame('HS300')
assert list(R.index)==sorted(x.end.unique())
matched=[];inter=[];risk=[];T={};N={};H=[];IC=[];A=[];raw=[]
def perf(r):
 v=(1+r).cumprod()
 return [v.iloc[-1]**(12/len(r))-1,r.std()*12**.5,r.mean()/r.std()*12**.5 if r.std() else 0,(v/v.cummax().clip(lower=1)-1).min(),v.iloc[-1]]
for date,g in z.groupby('end'):
 g=g.set_index('id')
 fac=['V','Q','C','S']
 p=g[fac].rank(pct=True).fillna(.5)
 g['score']=p[['V','Q','C']].mean(axis=1)
 g['base']=-g.PB_MRQ
 g=g.sort_index()
 def top(a,key='score',k=30):return a.nlargest(k,key)
 def mix(a,k=30):return top(top(a,'V',int(len(a)*.1)),k=k)
 e=g[g.V>=1.5];m=mix(g)
 models={'EW':g,'PB':top(g,'base'),'NC':top(g,'V'),'G':e,'M':m,'M15':mix(g,15),'M50':mix(g,50),'U':mix(g[g.UPDATE_DATE.str[:10]<g.signal]),'P':top(g[g.PB_MRQ<=1]),'CASH':top(g.assign(cash=(g.MONETARYFUNDS-g.TOTAL_LIABILITIES)/g.TOTAL_MARKET_CAP),'cash')}
 models.update({'X':e[~e.BOARD_NAME.str.contains('房地产',na=False)],'D':top(g[g.V>=1]),'F':e[(e.PE_TTM>0)&(e.PCF_OCF_TTM>0)],'L':e[(.8*e.TOTAL_CURRENT_ASSETS-e.TOTAL_LIABILITIES)/e.TOTAL_MARKET_CAP>=1.5],'J':top(g[g.V>=1],'V'),'K':top(g[g.V>=1],'Q'),'Z':top(g[g.V>=1],'C'),'W':top(g[~g.BOARD_NAME.str.contains('房地产',na=False)],'V')})
 pool=top(g,'V',int(len(g)*.1))
 # Identical industry counts and valuation pool, rank only on V.
 peer=pool.groupby('BOARD_NAME',dropna=False).cumcount()
 nind=m.BOARD_NAME.value_counts()
 twin=pool[peer<pool.BOARD_NAME.map(nind).fillna(0)]
 assert len(twin)==len(m)
 ex=g[~g.BOARD_NAME.str.contains('房地产',na=False)]
 models.update({'Twin':twin,'ME':mix(ex),'NV':top(g,'Vn'),'AV':top(g,'Va'),'GN':g[g.Vn>=1.5],'GA':g[g.Va>=1.5],
 'MV':top(pool.assign(vq=p.V+p.Q),'vq'),'MC':top(pool.assign(vc=p.V+p.C),'vc')})
 for u in [.05,.1,.2]:
  models['cut'+str(u)]=g[(g.V-u*g.TOTAL_CURRENT_ASSETS/g.TOTAL_MARKET_CAP)>=1.5]
 matched.append([date,len(set(twin.index)&set(m.index)),(m.BOARD_NAME.str.contains('房地产')).mean(),(e.BOARD_NAME.str.contains('房地产')).mean()])
 risk.append(e.reset_index()[['id','V','Vn','Va','buffer','TOTAL_CURRENT_ASSETS','TOTAL_LIABILITIES','TOTAL_MARKET_CAP','minor','inv','ar','BOARD_NAME','end']])
 # Within-industry partial associations in upper V decile
 a=p.loc[pool.index]; v=a.V; q=(a.Q+a.C)/2
 v=(v-v.mean())/v.std(); q=(q-q.mean())/q.std()
 Z=pd.DataFrame(dict(v=v,q=q,vq=v*q,size=a.S,y=pool.ret))
 Z=Z-Z.groupby(pool.BOARD_NAME).transform('mean')
 inter.append(np.linalg.lstsq(Z.iloc[:,:4],Z.y,rcond=None)[0])
 for j,t in enumerate([0,.5,.75,1,1.25,1.5]):models['B'+str(j)]=g[(g.V>=t)&(g.V<([.5,.75,1,1.25,1.5,np.inf][j]))]
 for key,h in models.items():
  if key not in T:T[key]=[];N[key]=[]
  wt=pd.Series(1/max(1,len(h)),index=h.index)
  q=wt.sub(T[key][-1][0] if T[key] else pd.Series(dtype=float),fill_value=0).abs().sum()
  ret=h.ret.mean() if len(h) else 0
  T[key].append((wt*(1+h.ret)/(1+ret),q,ret));N[key].append(len(h))
  if key in ['M','NC','G','D','F','X']:H.append(h.reset_index()[['id','signal','buy','end','BOARD_NAME','V','Q','C','score','ret']].assign(model=key))
 IC.append(p.corrwith(g.ret.rank()).tolist())
 X=sm.add_constant((p-p.mean())/p.std()).loc[g.index]
 f=np.linalg.lstsq(X,g.ret,rcond=None)[0]
 a=X.loc[m.index].mean().values*f
 A.append([*a,(g.ret-X@f).loc[m.index].mean()])
 raw.append([date,len(g),len(e),len(g[g.V>=1]),len(m),m.V.median(),m.Q.mean(),m.C.median()])
turn=pd.DataFrame({k:[j[1] for j in v] for k,v in T.items()},index=R.index)
gross=pd.DataFrame({k:[j[2] for j in v] for k,v in T.items()},index=R.index)
R=R.join((1+gross)*(1-turn*.001)-1)
N=pd.DataFrame(N,index=R.index)
A=pd.DataFrame(A,index=R.index,columns=['intercept','V','Q','C','size','resid'])
assert np.allclose(A.sum(axis=1),gross.M)
IC=pd.DataFrame(IC,columns=fac,index=R.index)
H=pd.concat(H)
sample=pd.DataFrame(raw,columns='date n strict cover m v q c'.split())
pd.DataFrame(matched,columns=['end','overlap','m_re','g_re']).to_csv('matched.csv',index=False)
pd.DataFrame(inter,index=R.index,columns=['V','Qplus','Interaction','size']).to_csv('interaction.csv')
pd.concat(risk).to_csv('risk.csv',index=False)
for k in ['sample','A','R','N','turn','gross','IC','H']:globals()[k].to_csv(k+'.csv')
S=R.apply(perf).T
Y=(1+R).groupby(R.index.str[:4]).prod()-1
print(S.round(3),N.describe().loc[['min','50%','max']].T,Y[['HS300','NC','G','M']].round(3),A.mean()*12,IC.mean(),len(z),len(x),sep='\n')

