"""One-year calls on large companies after a weekly RSI(14) below 30. Rules fixed before the run (2026-12-30).
Universe: members of the S&P 100 as remembered for about end 2006 (not today's winners) that still have Yahoo prices; missing names are listed.
Signal: weekly RSI(14, Wilder) closes below 30, none in the previous 13 weeks for that stock. Entry at the next session's close.
Contract: at-the-money call, 365 days. No option prices exist before 2025 here, so the premium is Black-Scholes with
sigma = half 252-day + half 60-day realised volatility, floor 15%, T-bill rate, trailing dividend yield; 3% paid away on each side.
Exits: (end) sold 30 days before expiry; (half) half sold at the first close at or above +100%, the rest at the end.
Comparison: the same contract on the same stocks bought every 4th week whatever the RSI. Second cut fixed now: price above / below the 200-week average.
PASS: average return above 0 with 95% low > 0 (bootstrap over calendar quarters), above the comparison, and positive in 2007-2016 and 2017-2026.
Real check: signals since January 2025 with real option closes (Polygon), and real premium against the model premium."""
import math
from scipy.special import ndtr
src=open('research/classics/duration_test.py').read(); exec(src[src.index('import math'):src.index('def one(z)')])
U='''AA AAPL ABT AEP AES AIG ALL AMGN AVP AXP BA BAC BAX BHI BMY C CAT CCU CI CL CMCSA COF COP COST CPB CSC CSCO CVS CVX D DD DELL DIS DOW EMC ETR EXC F FDX GD GE GM GOOG GS HAL HD HIG HNZ HON HPQ IBM INTC IP JNJ JPM KFT KO LEH LMT LTD MCD MDT MER MMM MO MRK MS MSFT NSC NSM NYX ORCL OXY PEP PFE PG QCOM RF RTN S SLB SLE SO T TGT TWX TXN TYC UNH UPS USB UTX VZ WB WFC WMB WMT WY XOM XRX NVDA AMZN'''.split()
U=[u for u in U if u not in('NVDA','AMZN','S','DOW','DELL','GM','DD','CCU')]   # no hindsight additions; reused tickers are other companies
MAP={'UTX':'RTX','HNZ':'KHC?','KFT':'MDLZ','LTD':'BBWI','BHI':'BKR','MMM':'MMM'}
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
def trade(X,i):
    D,C,V,R,Q=X; S=C[i]; t0=D[i]; j=int(np.searchsorted(D,t0+np.timedelta64(335,'D')))
    if j>=len(D) or not V[i]>0: return None
    p=bs(S,S,V[i],1,R[i],Q[i])*1.03; k=slice(i+1,j+1); day_n=((D[k]-t0)/np.timedelta64(1,'D')).astype(int); T=1-day_n/365; a=V[k]*np.sqrt(T); d1=(np.log(C[k]/S)+(R[k]-Q[k]+.5*V[k]**2)*T)/a
    g=(C[k]*np.exp(-Q[k]*T)*ndtr(d1)-S*np.exp(-R[k]*T)*ndtr(d1-a))*.97/p-1; e=g[-1]; o=dict(d=pd.Timestamp(t0),end=e,stock=C[j]/S-1,dd=C[i:j+1].min()/S-1,prem=p/S,iv=V[i])
    o.update(stats(day_n,g)); return o
def stats(n,g):
    a=int(g.argmax()); b=int(g.argmin()); o=dict(top=g[a],top_day=n[a],low=g[b],low_day=n[b],low_first=n[b]<n[a],before=min(g[:a+1].min(),0))
    for x in(.5,1,2): h=np.nonzero(g>=x)[0]; o[f'hit{x}']=len(h)>0; o[f'day{x}']=n[h[0]] if len(h) else np.nan; o[f't{x}']=g[h[0]] if len(h) else g[-1]; o[f'pre{x}']=min(g[:h[0]+1].min(),0) if len(h) else np.nan
    o['half']=.5*o['t1']+.5*g[-1]; o['hit']=o['hit1']
    for m in(3,6,9): o[f'm{m}']=g[min(int(np.searchsorted(n,round(m*30.4))),len(g)-1)]
    return o
sig=[]; base=[]; got=[]; no=[]; recent=[]
for u in U:
    z=get(MAP.get(u,u)) if '?' not in MAP.get(u,u) else None
    if z is None or len(z)<800 or z.index[0]>pd.Timestamp('2006-12-31'): no.append(u); continue
    c=z.Close.dropna(); z=z.loc[c.index]; got.append(u); r=np.log(c).diff(); v=(.5*r.rolling(252).std()+.5*r.rolling(60).std())*252**.5; v=v.clip(lower=.15)
    q=(z['Dividends'].rolling(252).sum()/c).clip(upper=.12).fillna(0); X=(c.index.values,c.values,v.values,rf.reindex(c.index).ffill().fillna(0).values,q.values)
    w=c.resample('W-FRI').last().dropna(); rs=rsi(w); ma=w.rolling(200).mean(); last=None
    for n,(t,x) in enumerate(rs.items()):
        if t<pd.Timestamp('2007-01-01') or not x==x: continue
        i=int(c.index.searchsorted(t+pd.Timedelta(days=1)))
        if i>=len(c): continue
        new=x<30 and (last is None or n-last>13)
        if x<30: last=n
        if new:
            if t>=pd.Timestamp('2025-01-01'): recent.append((MAP.get(u,u),c.index[i].date(),c.iloc[i],bs(1,1,X[2][i],1,X[3][i],X[4][i]),round(x,1)))
            a=trade(X,i)
            if a: sig.append({**a,'s':u,'up':bool(w.iloc[n]>ma.iloc[n]) if ma.iloc[n]==ma.iloc[n] else None})
        if n%4==0:
            a=trade(X,i)
            if a: base.append({**a,'s':u,'up':bool(w.iloc[n]>ma.iloc[n]) if ma.iloc[n]==ma.iloc[n] else None})
    print(u,len(c),len(sig),flush=True)
sig=pd.DataFrame(sig); base=pd.DataFrame(base)
def ci(d,k):
    g=d.groupby(d.d.dt.to_period('Q'))[k].agg(['sum','count']).values; o=[]
    for _ in range(4000): q=g[G.integers(0,len(g),len(g))]; o.append(q[:,0].sum()/q[:,1].sum())
    return np.percentile(o,[2.5,97.5])
M=['# One-year calls after weekly RSI below 30, large companies','',f'Stocks used {len(got)}: {" ".join(got)}. No data: {" ".join(no)}.','','Returns in % of the premium paid, model premiums.','','| Group | Trades | Stock up | Stock avg | Stock beats breakeven | Premium % of price | LEAPS win (end) | Avg end | Median end | Lost 80%+ | Reached +100% | Avg half rule | 95% low | 95% high | Median worst stock drop |','|'+'---|'*15]
def row(n,d):
    if len(d)<10: M.append(f'| {n} | {len(d)} | few |'); return
    lo,hi=ci(d,'half'); f=lambda x:f'{100*x:.0f}%'
    M.append(f"| {n} | {len(d)} | {f((d.stock>0).mean())} | {f(d.stock.mean())} | {f((d.stock>d.prem).mean())} | {f(d.prem.mean())} | {f((d.end>0).mean())} | {f(d.end.mean())} | {f(d.end.median())} | {f((d.end<=-.8).mean())} | {f(d.hit.mean())} | {f(d.half.mean())} | {f(lo)} | {f(hi)} | {f(d.dd.median())} |")
cut=pd.Timestamp('2017-01-01'); f=lambda x:f'{100*x:.0f}%'
def peaks(n,d):
    if len(d)<10: return
    b=lambda c:' / '.join(f(((d[c]>lo)&(d[c]<=hi)).mean()) for lo,hi in((0,30),(30,91),(91,182),(182,274),(274,400))); l=d[d.end<=0]
    M.append(f"\n### {n}: {len(d)} trades\n- Top value: average {f(d.top.mean())}, median {f(d.top.median())}, quarter to three quarters {f(d.top.quantile(.25))}..{f(d.top.quantile(.75))}; median day {d.top_day.median():.0f}; when (month 1 / 2-3 / 4-6 / 7-9 / 10-11): {b('top_day')}")
    M.append(f"- Low value: average {f(d.low.mean())}, median {f(d.low.median())}; median day {d.low_day.median():.0f}; when: {b('low_day')}; low came before the top {f(d.low_first.mean())}; median worst before the top {f(d.before.median())}")
    M.append('- Reached: '+'; '.join(f"+{100*x:.0f}% {f(d[f'hit{x}'].mean())} (median day {d[f'day{x}'].median():.0f}, three quarters by day {d[f'day{x}'].quantile(.75):.0f}, median worst before it {f(d[f'pre{x}'].median())})" for x in(.5,1,2)))
    M.append(f"- Losers at the end that had been up 50%: {f((l.top>=.5).mean())}; up 100%: {f((l.top>=1).mean())}")
    M.append('- Average result (win, 95% range): '+'; '.join(f"{t} {f(d[c].mean())} ({f((d[c]>0).mean())}, {f(ci(d,c)[0])}..{f(ci(d,c)[1])})" for t,c in(('sell all at +50% else end','t0.5'),('at +100% else end','t1'),('at +200% else end','t2'),('half at +100%','half'),('sold after 3 months','m3'),('6 months','m6'),('9 months','m9'),('end','end'))))
for n,d in(('RSI<30',sig),('any time',base)):
    row(n,d); row(n+' 2007-2016',d[d.d<cut]); row(n+' 2017-2026',d[d.d>=cut]); row(n+' above 200-week avg',d[d.up==True]); row(n+' below 200-week avg',d[d.up==False]); row(n+' without 2008-10..2009-06 and 2020-03..04',d[~(((d.d>='2008-10-01')&(d.d<='2009-06-30'))|((d.d>='2020-03-01')&(d.d<='2020-04-30')))])
M+=['','## Highest and lowest value of the contract (daily closes, after costs)']
for n,d in(('RSI<30',sig),('RSI<30, 2007-2016',sig[sig.d<cut]),('RSI<30, 2017-2026',sig[sig.d>=cut]),('any time',base)): peaks(n,d)
lo=[]; gs=sig.groupby(sig.d.dt.to_period('Q')).half.agg(['sum','count']); gb=base.groupby(base.d.dt.to_period('Q')).half.agg(['sum','count']); al=gs.join(gb,lsuffix='a',rsuffix='b',how='outer').fillna(0).values
for _ in range(4000): q=al[G.integers(0,len(al),len(al))].sum(0); lo.append(q[0]/q[1]-q[2]/q[3] if q[1] and q[3] else np.nan)
M+=['',f"Difference RSI<30 minus any time (half rule): {100*(sig.half.mean()-base.half.mean()):.0f} points, 95% range {np.round(100*np.nanpercentile(lo,[2.5,97.5]),0).tolist()}"]
bm=base.groupby(base.d.dt.to_period('Q')).half.mean(); M.append(f"Same-quarter comparison (each signal minus the average of all stocks bought that quarter): {100*(sig.half-sig.d.dt.to_period('Q').map(bm)).mean():.0f} points; stock {100*(sig.stock-sig.d.dt.to_period('Q').map(base.groupby(base.d.dt.to_period('Q')).stock.mean())).mean():.1f} points")
M+=['','## Signals by year (trades, win end, avg half rule)','','; '.join(f'{y}: {len(d)}, {100*(d.end>0).mean():.0f}%, {100*d.half.mean():.0f}%' for y,d in sig.groupby(sig.d.dt.year))]
# --- real prices
M+=['','## Real contracts, signals since January 2025','','| Stock | Entry | RSI | Expiry | Strike | Real premium % | Model % | Best | Worst | End or now | Half rule | State |','|'+'---|'*12]; real=[]; real_s=[]
for s,d,S0,mp,x in recent:
    if d<start.date(): continue
    try:
        t=pd.Timestamp(d); k=api(f'{B}/v3/reference/options/contracts',underlying_ticker=s,contract_type='call',as_of=str(d),limit=1000,**{'expiration_date.gte':str((t+pd.Timedelta(days=300)).date()),'expiration_date.lte':str((t+pd.Timedelta(days=480)).date()),'strike_price.gte':S0*.9,'strike_price.lte':S0*1.1}).get('results') or []
        if not k: M.append(f'| {s} | {d} | {x} | none listed |'); continue
        k=sorted(k,key=lambda q:(abs((pd.Timestamp(q['expiration_date'])-t).days-365)//20,abs(q['strike_price']-S0))); p=None
        for q in k[:6]:
            y=day(q['ticker'],d,min(pd.Timestamp(q['expiration_date']).date(),end.date())); y=y[y.index<=(t+pd.Timedelta(days=5)).date()] if False else y
            if len(y)>20 and (y.index[0]-d).days<=5: p=y; break
        if p is None: M.append(f'| {s} | {d} | {x} | no trades |'); continue
        E=pd.Timestamp(q['expiration_date']); T=(E-t).days/365; done=E-pd.Timedelta(days=30)<=end; p=p[[pd.Timestamp(a)<=E-pd.Timedelta(days=30) for a in p.index]]; e=p.iloc[0]*1.03; g=p.iloc[1:]*.97/e-1; h=g[g>=1]; en=g.iloc[-1]; hf=.5*h.iloc[0]+.5*en if len(h) else en
        rd=stats(np.array([(a-d).days for a in g.index]),g.values); real_s.append({**rd,'end':en,'done':done,'d':t}); real.append((done,en,hf,p.iloc[0]/S0/T**.5,mp,g.max(),g.min())); M.append(f"| {s} | {d} | {x} | {E.date()} | {q['strike_price']} | {100*p.iloc[0]/S0:.1f} | {100*mp*T**.5:.1f} | {100*g.max():.0f}% | {100*g.min():.0f}% | {100*en:.0f}% | {100*hf:.0f}% | {'closed' if done else 'open'} |")
    except Exception as z: M.append(f'| {s} | {d} | {x} | error {type(z).__name__} {z} |')
for n,Z in(('closed',[r for r in real if r[0]]),('open',[r for r in real if not r[0]]),('all',real)):
    if Z: a=np.array([r[1:] for r in Z],float); M+=['',f"{n}: {len(Z)} trades, win {100*(a[:,0]>0).mean():.0f}%, avg {100*a[:,0].mean():.0f}%, median {100*np.median(a[:,0]):.0f}%, half rule {100*a[:,1].mean():.0f}%, reached +100% {100*(a[:,4]>=1).mean():.0f}%, real/model premium {np.median(a[:,2]/a[:,3]):.2f}"]
rs=pd.DataFrame(real_s)
for n,d in(('Real contracts, closed',rs[rs.done]),('Real contracts, all',rs)): peaks(n,d)
open('research/classics/leaps.md','w').write('\n'.join(M)); print('\n'.join(M))
