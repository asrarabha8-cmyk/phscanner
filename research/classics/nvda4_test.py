"""NVDA 120/80 put spread by expiry: real price, model value if NVDA is at 80 in March, June, September, December 2027 or June 2028."""
import math
from scipy.special import ndtr
src=open('research/classics/duration_test.py').read(); exec(src[src.index('import math'):src.index('def one(z)')])
def Nc(x): return .5*(1+math.erf(x/2**.5))
def bs(S,K,v,t,r,q):
    if t<=0: return max(S-K,0.)
    a=v*math.sqrt(t); d=(math.log(S/K)+(r-q+.5*v*v)*t)/a; return S*math.exp(-q*t)*Nc(d)-K*math.exp(-r*t)*Nc(d-a)

td=pd.Timestamp.now(NY).date(); r=.043; put=lambda S,K,v,T:bs(S,K,v,T,r,0)-S+K*math.exp(-r*T) if T>0 else max(K-S,0)
W=[pd.Timestamp(x).date() for x in('2027-03-17','2027-06-17','2027-09-17','2027-12-17','2028-06-16')]; M=['| Expiry | 120P | 80P | Spread $ | '+' | '.join(f'at 80 on {w}' for w in W)+' |','|'+'---|'*9]
for e in('2027-06-17','2027-09-17','2027-12-17','2028-01-21','2028-06-16','2029-01-19'):
    E=pd.Timestamp(e).date(); q=[]
    for K in(120,80):
        p=day(f'O:NVDA{pd.Timestamp(e):%y%m%d}P{K*1000:08d}',(end-pd.Timedelta(days=9)).date(),td); q.append((float(p.iloc[-1]),p.index[-1]) if len(p) else (np.nan,None))
    M.append(f"| {e} | {100*q[0][0]:.0f} ({q[0][1]}) | {100*q[1][0]:.0f} ({q[1][1]}) | {100*(q[0][0]-q[1][0]):.0f} | "+' | '.join(f"{100*(put(80,120,.57,(E-w).days/365)-put(80,80,.6,(E-w).days/365)):.0f}" if w<=E else '0' for w in W)+' |')
open('research/classics/nvda4.md','w').write('\n'.join(M)); print('\n'.join(M))
