"""NVDA call, strike 200, about two years out: real price now, what the stock must reach, and how two-year calls on NVDA went since 2007 (model prices)."""
import math
from scipy.special import ndtr
src=open('research/classics/duration_test.py').read(); exec(src[src.index('import math'):src.index('def one(z)')])
def get(t,**k):
    for i in range(3):
        try:
            z=yf.download(t,start='2000-01-01',auto_adjust=False,actions=True,progress=False,**k)
            if len(z): z.columns=[c[0] if isinstance(c,tuple) else c for c in z.columns]; return z
        except Exception as e: print(t,e)
        time.sleep(3)
    return None
rf=(get('^IRX').Close/100).clip(lower=0)
def Nc(x): return .5*(1+math.erf(x/2**.5))
def bs(S,K,v,t,r,q):
    if t<=0: return max(S-K,0.)
    a=v*math.sqrt(t); d=(math.log(S/K)+(r-q+.5*v*v)*t)/a; return S*math.exp(-q*t)*Nc(d)-K*math.exp(-r*t)*Nc(d-a)
def rsi(c,n=14):
    d=c.diff(); u=d.clip(lower=0).ewm(alpha=1/n,adjust=False).mean(); l=(-d.clip(upper=0)).ewm(alpha=1/n,adjust=False).mean(); r=100*u/(u+l); r.iloc[:3*n]=np.nan; return r

d0=end.date(); px=day('NVDA',(end-pd.Timedelta(days=9)).date(),d0); S0=float(px.iloc[-1]); D=px.index[-1]; M=['# NVDA 200 call, two years','',f'NVDA {S0:.2f} on {D}','','| Expiry | Last trade day | Price $ | Breakeven | 2x at expiry | 3x | 8x | 3x needs stock % | IV | Value if stock flat after 1y | Stock needed after 1y for 3x |','|'+'---|'*11]
r0=float(rf.iloc[-1]); ks=api(f'{B}/v3/reference/options/contracts',underlying_ticker='NVDA',contract_type='call',limit=1000,**{'strike_price':200,'expiration_date.gte':str((end+pd.Timedelta(days=500)).date())}).get('results') or []
def solve(f,lo,hi):
    for _ in range(80):
        m=(lo+hi)/2; lo,hi=(m,hi) if f(m)<0 else (lo,m)
    return lo
for k in sorted(ks,key=lambda k:k['expiration_date']):
    p=day(k['ticker'],(end-pd.Timedelta(days=9)).date(),d0)
    if p.empty: continue
    q=float(p.iloc[-1]); s1=float(px.asof(p.index[-1])) if False else float(px[px.index<=p.index[-1]].iloc[-1]); T=(pd.Timestamp(k['expiration_date'])-pd.Timestamp(p.index[-1])).days/365; iv=solve(lambda v:bs(s1,200,v,T,r0,0)-q,.05,2); K=200
    M.append(f"| {k['expiration_date']} | {p.index[-1]} | {100*q:.0f} | {K+q:.0f} | {K+2*q:.0f} | {K+3*q:.0f} | {K+8*q:.0f} | {100*((K+3*q)/S0-1):.0f}% | {100*iv:.0f}% | {100*bs(s1,K,iv,T-1,r0,0):.0f} | {solve(lambda x:bs(x,K,iv,T-1,r0,0)-3*q,50,3000):.0f} |"); ratio=K/s1
z=get('NVDA'); c=z.Close.dropna(); r=np.log(c).diff(); v=(.5*r.rolling(252).std()+.5*r.rolling(60).std())*252**.5; q0=rf.reindex(c.index).ffill().fillna(0); m0=200/S0; o=[]
for i in range(int(c.index.searchsorted(pd.Timestamp('2007-01-01'))),len(c),5):
    t=c.index[i]; j=int(c.index.searchsorted(t+pd.Timedelta(days=700)))
    if j>=len(c): break
    K=c.iloc[i]*m0; p=bs(c.iloc[i],K,v.iloc[i],2,q0.iloc[i],0)*1.03; n=np.array([(x-t).days for x in c.index[i+1:j+1]]); g=np.array([bs(c.iloc[i+1+a],K,v.iloc[i+1+a],2-n[a]/365,q0.iloc[i+1+a],0) for a in range(0,len(n),3)])*.97/p; n=n[::3]; h=np.nonzero(g>=3)[0]
    o.append(dict(t=t,top=g.max(),td=n[g.argmax()],low=g.min(),ld=n[g.argmin()],h2=(g>=2).any(),h3=len(h)>0,h8=(g>=8).any(),d3=n[h[0]] if len(h) else np.nan,pre=g[:h[0]+1].min() if len(h) else np.nan,end=g[-1],stock=c.iloc[j]/c.iloc[i]-1,prem=p/c.iloc[i]))
o=pd.DataFrame(o); f=lambda x:f'{100*x:.0f}%'
M+=['',f'Model history, same strike distance ({m0:.2f} of price), bought every week, sold 1 month before expiry:','','| Period | Entries | Premium | Reached 2x | 3x | 8x | Median day 3x | Median worst before 3x | Median top (day) | Median low (day) | End under cost | Lost 80%+ at end | Stock 2y median |','|'+'---|'*13]
for l,d in(('2007-2026',o),('2007-2015',o[o.t<'2016']),('2016-2026',o[o.t>='2016'])):
    M.append(f"| {l} | {len(d)} | {f(d.prem.mean())} | {f(d.h2.mean())} | {f(d.h3.mean())} | {f(d.h8.mean())} | {d.d3.median():.0f} | {f(d.pre.median()-1)} | {f(d.top.median()-1)} ({d.td.median():.0f}) | {f(d.low.median()-1)} ({d.ld.median():.0f}) | {f((d.end<1).mean())} | {f((d.end<=.2).mean())} | {f(d.stock.median())} |")
M+=['','By entry year, reached 3x / ended under cost: '+'; '.join(f"{y} {f(d.h3.mean())}/{f((d.end<1).mean())}" for y,d in o.groupby(o.t.dt.year))]
open('research/classics/nvda.md','w').write('\n'.join(M)); print('\n'.join(M))
