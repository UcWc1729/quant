from fetch import *
import exchange_calendars as xc
dates=xc.get_calendar('XSHG').sessions_in_range('2018-03-01','2025-12-31')
dates=dates.difference(pd.to_datetime('2025-01-28 2025-02-04 2025-05-02 2025-05-05 2025-06-02 2025-10-06 2025-10-07 2025-10-08'.split()))
if __name__=='__main__':
 Path('raw').mkdir(exist_ok=True)
 with cf.ThreadPoolExecutor(5) as e:list(e.map(get,dates.strftime('%Y-%m-%d')))

