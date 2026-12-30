"""Are the dates of daily stock bars right? Raw timestamps against Yahoo."""
import math
from scipy.special import ndtr
src=open('research/classics/duration_test.py').read(); exec(src[src.index('import math'):src.index('def one(z)')])

M=[]
for t in('NVDA','KO','SPY','O:SPY290119C00700000'):
    y=None
    if ':' not in t: y=yf.download(t,start='2025-01-01',auto_adjust=False,progress=False); y.columns=[c[0] if isinstance(c,tuple) else c for c in y.columns]; y=y.Close
    for a,b in(('2025-07-07','2025-07-11'),('2026-02-02','2026-02-06'),('2026-12-21','2026-12-29')):
        r=api(f'{B}/v2/aggs/ticker/{t}/range/1/day/{a}/{b}',adjusted='false',sort='asc').get('results') or []
        for x in r:
            u=pd.Timestamp(x['t'],unit='ms',tz='UTC'); n=u.tz_convert(NY); M.append(f"{t} raw {u} NY {n:%a %Y-%m-%d %H:%M} close {x['c']}"+('' if y is None else f" yahoo same date {round(float(y.get(pd.Timestamp(n.date()),np.nan)),2)} next {round(float(y.get(pd.Timestamp(n.date())+pd.Timedelta(days=1),np.nan)),2)}"))
open('research/classics/dates.md','w').write('\n'.join(M)); print('\n'.join(M))
