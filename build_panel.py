from run import dates
import pandas as pd,numpy as np
from pathlib import Path
import os
os.chdir(Path(__file__).parent)
def file(d):return Path('raw')/(str(d.date())+'.csv.gz')
def read(d):
 return pd.read_csv(file(d),dtype={'SECURITY_CODE':str}).set_index('SECURITY_CODE')
def build():
 missing=[str(d.date()) for d in dates if not file(d).exists()]
 assert not missing,missing[:30]
 ds=[d for d in dates if file(d).exists()]
 a=pd.concat({d:read(d).CHANGE_RATE for d in ds},axis=1).T/100
 print(a.shape,a.min().min(),a.max().max())
 ends=a.groupby(a.index.to_period('M')).tail(1).index
 records=[]
 for start,end in zip(ends[:-1],ends[1:]):
  sig=a.index[a.index.get_loc(start)-1]
  x=read(sig)
  x=x[x.index.str.startswith(('00','30','60','68')) & ~x.BOARD_NAME.str.contains('银行|证券|保险|金融',na=False)&(x.PB_MRQ>0)]
  g=a.loc[(a.index>start)&(a.index<=end),x.index]
  x['terminal_missing']=g.iloc[-1].isna()
  x['ret']=(1+g.fillna(0)).prod()-1
  x['signal']=sig;x['buy']=start;x['end']=end
  x['buy_move']=a.loc[start,x.index]
  records.append(x)
 pd.concat(records).to_csv('panel.csv.gz')
if not Path('panel.csv.gz').exists():build()
