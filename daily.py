from pathlib import Path
import pandas as pd,sys
from run import dates
pool=pd.read_csv('H.csv',dtype={'id':str}).id.unique()
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('raw')
def read(d):
 a=pd.read_csv(root/(str(d.date())+'.csv.gz'),dtype={'SECURITY_CODE':str},usecols=['SECURITY_CODE','CHANGE_RATE'])
 return a.set_index('SECURITY_CODE').CHANGE_RATE.reindex(pool)/100
pd.DataFrame([read(d) for d in dates],index=dates).to_csv('daily.csv.gz')
