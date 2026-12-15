import pandas as pd,numpy as np
r=pd.read_csv('R.csv',index_col=0)
rng=np.random.default_rng(20261215)
out=[]
for length in [3,6,12]:
 j=(rng.integers(0,len(r),(5000,int(np.ceil(len(r)/length)),1))+np.arange(length))%len(r)
 j=j.reshape(5000,-1)[:,:len(r)]
 for k in ['NC','W','Twin']:
  v=np.expm1(np.log1p(r[['M',k]].values)[j].mean(axis=1)*12)
  out.append([length,k,*np.quantile(v[:,0]-v[:,1],[.025,.5,.975])])
s=pd.DataFrame(out,columns='length key lo median hi'.split())
s.to_csv('bootstrap.csv',index=False)
print(s)
print('share',(r.M>r.Twin).mean())
for k in ['NC','W','Twin']:
 x=np.log1p(r.M).rolling(36).sum()-np.log1p(r[k]).rolling(36).sum()
 print(k,(x>0).sum(),x.count())
