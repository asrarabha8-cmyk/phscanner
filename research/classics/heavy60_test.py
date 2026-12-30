"""TWO-MONTH version (expiry nearest 60 days, 45-75 allowed), fixed before the run (2026-12-29). Same rules as heavy_test.py, plus SPY/QQQ, a table
with a looser price rule (last trade of the whole day), and an exit at 50% or 21 days left. Original text:
Iron condor on quiet large stocks against volatile ones. Rules fixed before the run (2026-12-29).
Quiet: KO PG JNJ WMT PEP MCD VZ CL DUK SO MRK BRK.B. Volatile (comparison): NVDA TSLA AMD META COIN PLTR.
Entry: first session of every week, last 2 years. Price of a leg = its last trade between 14:00 and 16:00; all four legs must have one.
Expiry nearest 7, 14, 30 days. Short strikes ~20 delta, S*exp(-/+0.84*sd), sd = ATM straddle/(0.8*S). Wings: listed strike nearest one 0.6*sd further.
Exits: (a) hold to expiry; (b) when the condor can be bought back at <=50% of the credit, buy it back at the NEXT day's price (no picking of stale prints).
Costs per leg per side: $0.03 + $0.65 commission (also shown: $0.01 and $0.05). None at expiry if worthless.
Main table leaves out trades whose life contains an earnings report. PASS: average > 0, 95% low > 0 (bootstrap by blocks of 4 weeks), both years > 0."""
import math
from concurrent.futures import ThreadPoolExecutor
src=open('research/classics/duration_test.py').read(); exec(src[src.index('import math'):src.index('def one(z)')])
Q=['KO','PG','JNJ','WMT','PEP','MCD','VZ','CL','DUK','SO','MRK','BRK.B']; W=['NVDA','TSLA','AMD','META','COIN','PLTR']; X=['SPY','QQQ']
def intra(t,a,b):
    r=api(f'{B}/v2/aggs/ticker/{t}/range/5/minute/{a}/{b}',adjusted='false',sort='asc',limit=50000).get('results') or []
    s=pd.Series({pd.Timestamp(x['t'],unit='ms',tz='UTC').tz_convert(NY):x['c'] for x in r},dtype=float)
    if s.empty: return s,s
    s=s.between_time('09:30','15:59'); return s.groupby(s.index.date).last(),s.between_time('14:00','15:59').groupby(s.between_time('14:00','15:59').index.date).last()
def one(z):
    s,d,dte,px=z; S=px[d]; t=pd.Timestamp(d)
    ref=lambda cp,**q: api(f'{B}/v3/reference/options/contracts',underlying_ticker=s,contract_type=cp,as_of=str(d),limit=1000,**q).get('results') or []
    ex=sorted({k['expiration_date'] for k in ref('call',**{'expiration_date.gte':str((t+pd.Timedelta(days=dte-15)).date()),'expiration_date.lte':str((t+pd.Timedelta(days=dte+15)).date()),'strike_price.gte':S*.95,'strike_price.lte':S*1.05})},key=lambda e:abs((pd.Timestamp(e)-t).days-dte))
    if not ex: return 'no expiry'
    e=ex[0]; E=pd.Timestamp(e).date()
    if E>=end.date(): return 'not expired'
    ks={cp:{k['strike_price']:k['ticker'] for k in ref(cp,**{'expiration_date':e,'strike_price.gte':S*.6,'strike_price.lte':S*1.6}) if k.get('shares_per_contract',100)==100} for cp in('call','put')}
    both=set(ks['call'])&set(ks['put'])
    if not both: return 'no strikes'
    k0=min(both,key=lambda k:abs(k-S)); a,b=intra(ks['call'][k0],d,d)[0],intra(ks['put'][k0],d,d)[0]
    if a.empty or b.empty: return 'no trade in a leg'
    # correction after run 1: solve the off-centre straddle for sd (normal model); run 1 subtracted |S-K|, which made sd too small
    m=abs(S-k0); v=a.iloc[0]+b.iloc[0]; lo,hi=1e-4*S,2*S
    st=lambda q: 2*q*math.exp(-.5*(m/q)**2)/math.sqrt(2*math.pi)+m*math.erf(m/q/math.sqrt(2))
    if v<=m*1.02: return 'bad prices'
    for _ in range(60):
        c=(lo+hi)/2; lo,hi=(c,hi) if st(c)<v else (lo,c)
    sd=lo/S
    near=lambda cp,x,f:min([k for k in ks[cp] if f(k)] or [None],key=lambda k:abs(k-x) if k else 0)
    ps=near('put',S*math.exp(-.84*sd),lambda k:k<S); cs=near('call',S*math.exp(.84*sd),lambda k:k>S)
    if ps is None or cs is None: return 'no strikes'
    pl=near('put',ps-.6*sd*S,lambda k:k<ps); cl=near('call',cs+.6*sd*S,lambda k:k>cs)
    if pl is None or cl is None: return 'no strikes'
    LL=[intra(x,d,E) for x in(ks['put'][ps],ks['put'][pl],ks['call'][cs],ks['call'][cl])]; L=[x[1] for x in LL]; strict=not any(x.empty or x.index[0]!=d for x in L)
    if not strict: L=[x[0] for x in LL]
    if any(x.empty or x.index[0]!=d for x in L): return 'no trade in a leg'
    D=[x for x in px.index if d<=x<=E]; v0=px[D].values
    if (E-D[-1]).days>1 or (abs(np.diff(np.log(v0)))>.4).any(): return 'split'
    F=v0[-1]; val=max(ps-F,0)-max(pl-F,0)+max(F-cs,0)-max(F-cl,0); J=pd.concat(L,axis=1,join='inner'); V=J[0]-J[1]+J[2]-J[3]; cr=V.iloc[0]; w=max(ps-pl,cl-cs)
    if cr<=0 or cr>=w: return 'bad prices'
    x=V[V.index<E]; g=[i for i in range(1,len(x)) if x.iloc[i]<=.5*cr]; back=x.iloc[g[0]+1] if g and g[0]+1<len(x) else None
    g2=[i for i in range(1,len(x)) if x.iloc[i]<=.5*cr or (E-x.index[i]).days<=21]; back2=x.iloc[g2[0]+1] if g2 and g2[0]+1<len(x) else None
    return dict(s=s,d=d,dte=dte,cr=cr,w=w,val=val,back=back,back2=back2,strict=strict,mv=abs(F/S-1)/(.8*sd),sd=sd*math.sqrt(365/max((E-d).days,1)),E=E,out=F<ps or F>cs,tr=V.min()/cr)
def pnl(r,x,sl=.03):
    f=4*(sl+.0065)
    if x=='half' and r['back'] is not None: return 100*(r['cr']-max(r['back'],0)-2*f)
    if x=='half/21d' and r['back2'] is not None: return 100*(r['cr']-max(r['back2'],0)-2*f)
    return 100*(r['cr']-r['val']-f-(f if r['val']>0 else 0))
A=[]; miss={}; ern={}
for s in Q+W+X:
    try: ern[s]=[x.date() for x in yf.Ticker(s.replace('.','-')).get_earnings_dates(limit=24).index] if s not in X else []
    except Exception as z: print('earnings',s,z); ern[s]=None
    px=day(s,start.date(),end.date()); ix=pd.DatetimeIndex(px.index); wk=pd.Series(px.index,index=ix).groupby(ix.to_period('W')).first().tolist()
    for dte in(60,):
        with ThreadPoolExecutor(12) as ex: R=list(ex.map(one,[(s,d,dte,px) for d in wk]))
        for r in R:
            if isinstance(r,str): miss.setdefault(((s in Q)-(s in X),dte),{}).setdefault(r,0); miss[(s in Q)-(s in X),dte][r]+=1
            else: r['ern']=None if ern[s] is None else any(r['d']<=x<=r['E'] for x in ern[s]); A.append(r)
    print(s,len(px),len(ern[s] or []),sum(r['s']==s for r in A),flush=True)
def ci(R,p):
    k=pd.Series(p).groupby([pd.Timestamp(r['d']).to_period('W').ordinal for r in R]).agg(['sum','count']); a=k.values; n=len(a); b=min(4,n); o=[]
    for _ in range(4000):
        q=np.concatenate([a[i:i+b] for i in G.integers(0,n-b+1,n//b+1)])[:n]; o.append(q[:,0].sum()/q[:,1].sum())
    return np.percentile(o,[2.5,97.5])
H='| Group | Days | Exit | Trades | Win | Avg credit | Avg max loss | Avg $ | 95% low | 95% high | % of risk | Avg win | Avg loss | 2025 | 2026 | Worst | at $0.01 | at $0.05 | Verdict |'
M=['# Iron condor on quiet large stocks','','$ per condor after costs, two-month contracts.','',H,'|'+'---|'*19]
mid=pd.Timestamp('2026-01-01').date()
def row(n,R,x,dte):
    if len(R)<15: M.append(f'| {n} | {dte} | {x} | {len(R)} | too few |'); return
    p=np.array([pnl(r,x) for r in R]); lo,hi=ci(R,p); w,l=p[p>0],p[p<=0]; k=np.array([r['d']<mid for r in R]); rk=np.array([100*(r['w']-r['cr']) for r in R]); a,b=p[k].mean(),p[~k].mean()
    M.append(f"| {n} | {dte} | {x} | {len(p)} | {100*(p>0).mean():.0f}% | {100*np.mean([r['cr'] for r in R]):.0f} | {rk.mean():.0f} | {p.mean():.1f} | {lo:.1f} | {hi:.1f} | {100*p.sum()/rk.sum():.1f} | {w.mean() if len(w) else 0:.0f} | {l.mean() if len(l) else 0:.0f} | {a:.1f} | {b:.1f} | {p.min():.0f} | {np.mean([pnl(r,x,.01) for r in R]):.1f} | {np.mean([pnl(r,x,.05) for r in R]):.1f} | {'PASS' if p.mean()>0 and lo>0 and a>0 and b>0 else 'FAIL'} |")
gp=(('quiet',Q),('volatile',W),('index',X)); no=[r for r in A if r['ern'] is not True]; M.pop(); M.pop()
for t,Z in(('Strict prices (every leg traded 14:00-16:00), earnings allowed',[r for r in A if r['strict']]),('Strict prices, no earnings',[r for r in no if r['strict']]),('Looser prices (last trade of the day), earnings allowed',A),('Looser prices, no earnings',no)):
    M+=['','## '+t,'',H,'|'+'---|'*19]
    for g,S0 in gp:
        for x in('hold','half','half/21d'): row(g,[r for r in Z if r['s'] in S0],x,60)
no=A
M+=['','## Real move against priced move (1.00 = as priced), all trades','','| Group | Days | Trades | Mean ratio | Implied vol | Closed outside short strikes | % of risk per trade (mean) |','|'+'---|'*7]
for g,S0 in gp:
    for dte in(60,):
        R=[r for r in no if r['s'] in S0 and r['dte']==dte]
        if R: M.append(f"| {g} | {dte} | {len(R)} | {np.mean([r['mv'] for r in R]):.2f} | {100*np.mean([r['sd'] for r in R]):.0f}% | {100*np.mean([r['out'] for r in R]):.0f}% | {100*np.mean([pnl(r,'hold')/100/(r['w']-r['cr']) for r in R]):.1f} |")
M+=['','## By stock, hold, all: trades / win / avg $','','| Stock | 60 |','|---|---|']
for s in Q+W+X:
    c=[]
    for dte in(60,):
        p=np.array([pnl(r,'hold') for r in no if r['s']==s and r['dte']==dte]); c.append(f'{len(p)} / {100*(p>0).mean():.0f}% / {p.mean():.0f}' if len(p) else '-')
    M.append(f'| {s} | '+' | '.join(c)+' |')
M+=['',f'Skipped (quiet?, days): {miss}','',f"Earnings dates found: { {s:len(v or []) for s,v in ern.items()} }"]
# --- robustness of the one cell that passed (quiet, strict prices, no earnings, hold). No rule changed.
def ci9(R,p,b=9):
    a=pd.Series(p,index=[pd.Timestamp(r['d']).to_period('W').ordinal for r in R]).groupby(level=0).agg(['sum','count']); a=a.reindex(range(a.index.min(),a.index.max()+1),fill_value=0).values; n=len(a); o=[]
    for _ in range(6000):
        q=np.concatenate([a[i:i+b] for i in G.integers(0,n-b+1,n//b+1)])[:n]
        if q[:,1].sum(): o.append(q[:,0].sum()/q[:,1].sum())
    return np.percentile(o,[2.5,97.5])
R0=[r for r in A if r['strict'] and r['ern'] is not True and r['s'] in Q]; P0=np.array([pnl(r,'hold') for r in R0])
M+=['','## Robustness: quiet, strict, no earnings, hold','']
for b in(4,9,13): M.append(f'- 95% range with blocks of {b} weeks: {ci9(R0,P0,b).round(1).tolist()}')
sy=sorted({r['s'] for r in R0}); sm=np.array([P0[[r['s']==x for r in R0]].mean() for x in sy]); 
M.append('- By stock (trades, win, avg $): '+'; '.join(f"{x} {sum(r['s']==x for r in R0)}, {100*(P0[[r['s']==x for r in R0]]>0).mean():.0f}%, {m:.0f}" for x,m in zip(sy,sm)))
M.append('- Average without each stock: '+'; '.join(f"{x} {P0[[r['s']!=x for r in R0]].mean():.0f}" for x in sy))
o=[]
for _ in range(6000): o.append(np.concatenate([P0[[r['s']==x for r in R0]] for x in G.choice(sy,len(sy))]).mean())
M.append(f'- 95% range resampling stocks: {np.percentile(o,[2.5,97.5]).round(1).tolist()}')
qk=pd.Series(P0).groupby([str(pd.Timestamp(r['d']).to_period('Q')) for r in R0]).agg(['count','mean',lambda x:(x>0).mean()]); M.append('- By entry quarter (trades, avg $, win): '+'; '.join(f'{k} {int(v.iloc[0])}, {v.iloc[1]:.0f}, {100*v.iloc[2]:.0f}%' for k,v in qk.iterrows()))
# one trade at a time per stock, no overlap
last={}; pick=[]
for r,x in sorted(zip(R0,P0),key=lambda z:z[0]['d']):
    if r['s'] in last and r['d']<=last[r['s']]: continue
    last[r['s']]=r['E']; pick.append((r['E'],x,r['w']-r['cr']))
q=np.array([x for _,x,_ in sorted(pick)]); cu=np.r_[0,q.cumsum()]
M.append(f'- No overlap inside a stock: {len(q)} trades, win {100*(q>0).mean():.0f}%, avg {q.mean():.0f}, total {q.sum():.0f}, worst {q.min():.0f}, max drawdown {(np.maximum.accumulate(cu)-cu).max():.0f}, t {q.mean()/q.std(ddof=1)*len(q)**.5:.2f}')
M.append(f"- Move ratio in this cell {np.mean([r['mv'] for r in R0]):.2f}; closed outside {100*np.mean([r['out'] for r in R0]):.0f}%; with earnings inside: "+(lambda Z:f"{len(Z)} trades, avg {np.mean([pnl(r,'hold') for r in Z]):.0f}, ratio {np.mean([r['mv'] for r in Z]):.2f}")([r for r in A if r['strict'] and r['ern'] and r['s'] in Q]))
M.append(f"- Days to expiry in this cell: mean {np.mean([(r['E']-r['d']).days for r in R0]):.0f}")
open('research/classics/heavy60.md','w').write('\n'.join(M)); print('\n'.join(M))
# rerun 2026-12-30: right dates for recent daily stock bars
