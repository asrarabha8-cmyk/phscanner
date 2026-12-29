"""Harder check of the exits found in excursion_test.py. Fixed before the run (2026-12-29).
Entry credit: a 5-minute bar between 15:30 and 16:00 in which every leg traded, last prices minus $0.02 per leg.
Target fill: only in a 5-minute bar in which every leg traded, buying the short legs at the bar's high and selling the long legs at its low, and only
if that worst price still meets the target. No stop. Otherwise settle at expiry. Commission $0.65 per leg per side.
Exits frozen: 50% of credit for every version, plus the ones picked earlier (30-day put spread 90%, 45-day put spread 75%).
Periods: the last two years, and all earlier years for which option prices are available."""
import math,itertools
from concurrent.futures import ThreadPoolExecutor
src=open('research/classics/duration_test.py').read(); src=src[src.index('import math'):src.index("    P=[x.reindex(D)")]
src=src.replace("[day(ks['put'][ps],d,E),day(ks['put'][pl],d,E),day(ks['call'][cs],d,E),day(ks['call'][cl],d,E)]","[intra(k,d,E) for k in(ks['put'][ps],ks['put'][pl],ks['call'][cs],ks['call'][cl])]").replace("x.empty or x.index[0]!=d for x in L","x.empty or x.index[0].date()!=d for x in L")
def intra(t,a,b):
    r=api(f'{B}/v2/aggs/ticker/{t}/range/5/minute/{a}/{b}',adjusted='false',sort='asc',limit=50000).get('results') or []
    s=pd.DataFrame({pd.Timestamp(x['t'],unit='ms',tz='UTC').tz_convert(NY):(x['h'],x['l'],x['c']) for x in r}).T; return s.between_time('09:30','15:59') if len(s) else s
src+='''    F=px[D[-1]]; iv=[max(ps-F,0),max(pl-F,0),max(F-cs,0),max(F-cl,0)]; sg=[1,-1,1,-1]; out=dict(d=d,s=s,dte=dte)
    for nm,ix,w in(('put spread',(0,1),ps-pl),('iron condor',(0,1,2,3),max(ps-pl,cl-cs))):
        J=pd.concat([L[i] for i in ix],axis=1,join='inner').sort_index(); n=len(ix); e=J[(J.index.date==d)&(J.index>=pd.Timestamp(d,tz=NY)+pd.Timedelta(hours=15,minutes=30))]
        if e.empty: continue
        cr=sum(sg[i]*e.iloc[-1,3*q+2] for q,i in enumerate(ix))-.02*n; K=J[J.index>e.index[-1]]
        if cr<=.1 or w-cr<=.2: continue
        worst=sum((K.iloc[:,3*q].values if sg[i]>0 else -K.iloc[:,3*q+1].values) for q,i in enumerate(ix)) if len(K) else np.array([])
        out[nm]=dict(cr=cr,w=w,cost=worst,when=[x.date() for x in K.index],v=sum(sg[i]*iv[i] for i in ix),legs=n,D=D)
    return out
'''
exec(src)

def pnl(r,t):
    cr=r['cr']; f=.0065*r['legs']; k=np.nonzero(r['cost']<=cr*(1-t))[0] if t else []
    if len(k): c=max(cr*(1-t),0); return 100*(cr-c-2*f),r['D'].index(r['when'][k[0]])
    return 100*(cr-r['v']-f-(f+.02*r['legs'] if r['v']>0 else 0)),len(r['D'])-1
def ci(x,b=16):
    x=np.array(x); n=len(x); b=min(b,max(1,n//3)); z=[np.concatenate([x[i:i+b] for i in G.integers(0,n-b+1,n//b+1)])[:n].mean() for _ in range(4000)]; return np.percentile(z,[2.5,97.5])
probe=api(f'{B}/v3/reference/options/contracts',underlying_ticker='SPY',contract_type='put',as_of='2022-06-13',expiration_date='2022-07-15',strike_price=370,limit=5).get('results') or []
if probe:
    q=api(f"{B}/v2/aggs/ticker/{probe[0]['ticker']}/range/1/day/2022-06-13/2022-07-15",adjusted='false'); print('probe 2022',q.get('status'),q.get('message'),len(q.get('results') or []),flush=True)
A=[]; first=pd.Timestamp('2021-01-04')
for s in('SPY','QQQ'):
    px=pd.concat([day(s,'2020-12-01','2023-12-31'),day(s,'2024-01-01',end.date())]) ; px=px[~px.index.duplicated()]; ix=pd.DatetimeIndex(px.index); print(s,ix[0].date(),len(px),flush=True)
    wk=[d for d in pd.Series(px.index,index=ix).groupby(ix.to_period('W')).first() if pd.Timestamp(d)>=first]
    for dte in(7,14,30,45):
        with ThreadPoolExecutor(12) as ex: R=[r for r in ex.map(one,[(s,d,dte,px) for d in wk]) if r]
        A+=R; print(s,dte,len(R),min((r['d'] for r in R),default=None),flush=True)
M=['# Target exits under strict fills','','| Days | Trade | Target | Period | Trades | Target filled | Win | Avg credit | Max loss | Avg $ | 95% low | 95% high | Avg win | Avg loss | Worst | Max DD | Sessions held | Hold to the end $ |','|'+'---|'*18]
old=pd.Timestamp('2025-01-01').date(); V=[(x,nm,.5) for x in(7,14,30,45) for nm in('put spread','iron condor')]+[(30,'put spread',.9),(45,'put spread',.75)]
def line(lab,x0,nm,t,R):
    if len(R)<15: return
    p=np.array([pnl(r,t) for r in R]); x=p[:,0]; lo,hi=ci(x); w,l=x[x>0],x[x<=0]; cu=np.r_[0,x.cumsum()]; hit=np.mean([bool((r['cost']<=r['cr']*(1-t)).any()) for r in R])
    M.append(f"| {x0} | {nm} | {t:.0%} | {lab} | {len(x)} | {100*hit:.0f}% | {100*(x>0).mean():.0f}% | {100*np.mean([r['cr'] for r in R]):.0f} | {100*np.mean([r['w']-r['cr'] for r in R]):.0f} | {x.mean():.1f} | {lo:.1f} | {hi:.1f} | {w.mean() if len(w) else 0:.0f} | {l.mean() if len(l) else 0:.0f} | {x.min():.0f} | {(np.maximum.accumulate(cu)-cu).max():.0f} | {p[:,1].mean():.0f} | {np.mean([pnl(r,None)[0] for r in R]):.1f} |")
for x0,nm,t in V:
    R=[(r['d'],r[nm]) for r in sorted(A,key=lambda r:(r['d'],r['s'])) if r['dte']==x0 and nm in r]
    line('before 2025',x0,nm,t,[r for d,r in R if d<old]); line('2025 on',x0,nm,t,[r for d,r in R if d>=old])
M+=['','## By year, average $ (trades)','','| Days | Trade | Target | '+' | '.join(str(y) for y in range(2021,2027))+' |','|'+'---|'*9]
for x0,nm,t in V:
    R=[(r['d'].year,pnl(r[nm],t)[0]) for r in A if r['dte']==x0 and nm in r]; M.append(f"| {x0} | {nm} | {t:.0%} | "+' | '.join((lambda z:f'{np.mean(z):.0f} ({len(z)})' if z else '-')([p for y0,p in R if y0==y]) for y in range(2021,2027))+' |')
open('research/classics/strict.md','w').write('\n'.join(M)); print('\n'.join(M))
