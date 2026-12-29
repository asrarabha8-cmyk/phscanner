"""Put credit spread against iron condor by holding time. Rules fixed before the run (2026-12-29).
Entry: every Monday (first session of the week) at the option day-bar close, SPY and QQQ, last 2 years.
Expiry: the listed one nearest 7, 14, 30 and 45 calendar days. Short strikes about 20 delta: S*exp(-/+0.84*sd), sd = at-the-money
straddle/(0.8*S), nearest listed strike; wings about $5 further. Exits on daily closes: (a) hold to expiry, (b) take 50% of the credit, or
close at 2x credit loss, or (30/45 day) with 21 days left. Costs $0.02 + $0.65 commission per leg per side; none if all legs expire worthless.
PASS: average > 0 with 95% low > 0 (bootstrap in blocks of 8 entries because trades overlap) and both halves positive."""
import math
from concurrent.futures import ThreadPoolExecutor
src=open('research/classics/stocks_test.py').read(); exec(src[src.index('import os'):src.index('SY=')]); exec(src[src.index('KEY='):src.index('def bars')])
end=pd.Timestamp.now(NY).normalize().tz_localize(None)-pd.Timedelta(days=1); start=end-pd.DateOffset(years=2)+pd.Timedelta(days=3); G=np.random.default_rng(4)
def day(t,a,b):
    r=api(f'{B}/v2/aggs/ticker/{t}/range/1/day/{a}/{b}',adjusted='false',sort='asc',limit=5000).get('results') or []
    return pd.Series({pd.Timestamp(x['t'],unit='ms',tz='UTC').tz_convert(NY).date():x['c'] for x in r},dtype=float)
def one(z):
    s,d,dte,px=z; S=px[d]; t=pd.Timestamp(d)
    def ref(cp,**q): 
        out=[];j=api(f'{B}/v3/reference/options/contracts',underlying_ticker=s,contract_type=cp,as_of=str(d),limit=1000,**q); out+=j.get('results') or []
        return out
    ex=sorted({k['expiration_date'] for k in ref('call',**{'expiration_date.gte':str((t+pd.Timedelta(days=dte-4)).date()),'expiration_date.lte':str((t+pd.Timedelta(days=dte+5)).date()),'strike_price.gte':S-3,'strike_price.lte':S+3})},key=lambda e:abs((pd.Timestamp(e)-t).days-dte))
    if not ex: return None
    e=ex[0]; E=pd.Timestamp(e).date()
    if E>=end.date(): return None
    ks={cp:{k['strike_price']:k['ticker'] for k in ref(cp,**{'expiration_date':e,'strike_price.gte':S*.8,'strike_price.lte':S*1.15})} for cp in('call','put')}
    if not ks['call'] or not ks['put']: return None
    near=lambda cp,x:min(ks[cp],key=lambda k:abs(k-x)); k0=near('call',S)
    if k0 not in ks['put']: return None
    a,b=day(ks['call'][k0],d,d),day(ks['put'][k0],d,d)
    if a.empty or b.empty: return None
    sd=(a.iloc[0]+b.iloc[0])/(.8*S); ps=near('put',S*math.exp(-.84*sd)); pl=near('put',ps-5); cs=near('call',S*math.exp(.84*sd)); cl=near('call',cs+5)
    L=[day(ks['put'][ps],d,E),day(ks['put'][pl],d,E),day(ks['call'][cs],d,E),day(ks['call'][cl],d,E)]
    if any(x.empty or x.index[0]!=d for x in L) or pl>=ps or cl<=cs: return None
    D=[x for x in px.index if d<=x<=E]; 
    if D[-1]!=E and (E-D[-1]).days>1: return None
    P=[x.reindex(D).ffill().values for x in L]; F=px[D[-1]]; iv=[max(ps-F,0),max(pl-F,0),max(F-cs,0),max(F-cl,0)]; sg=[1,-1,1,-1]; out=dict(d=d,s=s,dte=dte)
    for nm,ix,w in(('put spread',(0,1),ps-pl),('iron condor',(0,1,2,3),max(ps-pl,cl-cs))):
        cr=sum(sg[i]*P[i][0] for i in ix); n=len(ix); fee=.0265*n; V=sum(sg[i]*P[i] for i in ix); v=sum(sg[i]*iv[i] for i in ix); risk=w-cr
        if cr<=.1 or risk<=.2: return None
        out[nm,'hold']=(100*(cr-v-fee-(fee if v>0 else 0)),100*risk,100*cr,len(D)-1)
        r=out[nm,'hold']
        for j in range(1,len(D)-1):
            if V[j]<=.5*cr or V[j]>=3*cr or (dte>=30 and (E-D[j]).days<=21): r=(100*(cr-V[j]-2*fee),100*risk,100*cr,j); break
        out[nm,'managed']=r
    return out
M=['# Put spread against iron condor, by holding time','','$ per one spread after costs, real option closes, weekly entries.','','| Symbol | Days to expiry | Trade | Exit | Trades | Win | Avg credit | Max loss | Avg $ | 95% low | 95% high | % of risk | Avg win | Avg loss | Half 1 | Half 2 | Worst | Max DD | Avg sessions held | Verdict |','|'+'---|'*20]
A=[]; miss={}
for s in('SPY','QQQ'):
    px=day(s,start.date(),end.date()); ix=pd.DatetimeIndex(px.index); wk=pd.Series(px.index,index=ix).groupby(ix.to_period('W')).first().tolist()
    for dte in(7,14,30,45):
        with ThreadPoolExecutor(10) as ex: R=list(ex.map(one,[(s,d,dte,px) for d in wk]))
        miss[s,dte]=sum(r is None for r in R); A+=[r for r in R if r]
def row(n,R,dte,nm,x):
    z=np.array([r[nm,x] for r in R]); p=z[:,0]; m=len(p); bl=8; bs=[]
    for _ in range(4000):
        st=G.integers(0,max(1,m-bl+1),m//bl+1); bs.append(np.concatenate([p[i:i+bl] for i in st])[:m].mean())
    lo,hi=np.percentile(bs,[2.5,97.5]); h=m//2; cu=np.r_[0,p.cumsum()]; w,l=p[p>0],p[p<=0]; ok=p.mean()>0 and lo>0 and p[:h].mean()>0 and p[h:].mean()>0
    M.append(f"| {n} | {dte} | {nm} | {x} | {m} | {100*(p>0).mean():.0f}% | {z[:,2].mean():.0f} | {z[:,1].mean():.0f} | {p.mean():.1f} | {lo:.1f} | {hi:.1f} | {100*p.sum()/z[:,1].sum():.1f} | {w.mean() if len(w) else 0:.0f} | {l.mean() if len(l) else 0:.0f} | {p[:h].mean():.1f} | {p[h:].mean():.1f} | {p.min():.0f} | {(np.maximum.accumulate(cu)-cu).max():.0f} | {z[:,3].mean():.0f} | {'PASS' if ok else 'FAIL'} |")
for s in('SPY','QQQ'):
    for dte in(7,14,30,45):
        R=sorted([r for r in A if r['s']==s and r['dte']==dte],key=lambda r:r['d'])
        if len(R)<20: M.append(f'| {s} | {dte} | too few: {len(R)} |'); continue
        for nm in('put spread','iron condor'):
            for x in('hold','managed'): row(s,R,dte,nm,x)
M+=['',f'Skipped weeks (no price or not expired yet): {miss}']; open('research/classics/duration.md','w').write('\n'.join(M)); print('\n'.join(M))
