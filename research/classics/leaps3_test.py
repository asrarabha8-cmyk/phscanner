"""Follow-up to leaps2_test.py, written AFTER seeing it (2026-12-30), so exploratory: is the profit of weekly RSI<30 calls only in weeks when many
large companies are oversold together? Breadth = number of the 80 stocks with weekly RSI below 30 at the same close (known on the day).
Groups fixed before this run: 1-2, 3-7, 8+. Also: SPY one-year call bought in the first week breadth reaches 8 (none in the previous 13 weeks),
and a realistic buyer who takes 2 stocks per calendar month chosen at random."""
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

spy=get('SPY').Close.dropna(); s200=spy>spy.rolling(200).mean(); s50=spy>spy.rolling(50).mean(); dd=spy/spy.rolling(252).max()-1
rows=[]; ctl=[]; BR={}
for u in U:
    z=get(MAP.get(u,u)) if '?' not in MAP.get(u,u) else None
    if z is None or len(z)<800 or z.index[0]>pd.Timestamp('2006-12-31'): continue
    c=z.Close.dropna(); z=z.loc[c.index]; r=np.log(c).diff(); v=((.5*r.rolling(252).std()+.5*r.rolling(60).std())*252**.5).clip(lower=.15)
    q=(z['Dividends'].rolling(252).sum()/c).clip(upper=.12).fillna(0); X=(c.index.values,c.values,v.values,rf.reindex(c.index).ffill().fillna(0).values,q.values)
    w=c.resample('W-FRI').last().dropna(); rs=rsi(w).values; m10=w.rolling(10).mean().values; W=w.values; last=None
    at=lambda n:int(c.index.searchsorted(w.index[n]+pd.Timedelta(days=1)))
    mk=[x.reindex(w.index,method='ffill').values for x in(s200,s50,dd)]
    def put(nm,n,x,part=None):
        i=at(n)
        if i<len(c) and w.index[n]>=pd.Timestamp('2007-01-01'):
            t=trade(X,i)
            if t: rows.append({**t,'s':u,'wk':w.index[n],'v':nm,'rsi':x,'part':part})
    for n in range(len(w)):
        x=rs[n]
        if not x==x: continue
        BR[w.index[n]]=BR.get(w.index[n],0)+(x<30)
        if n%4==0 and w.index[n]>=pd.Timestamp('2007-01-01') and at(n)<len(c):
            t=trade(X,at(n))
            if t: ctl.append({**t,'s':u,'m200':bool(mk[0][n]),'dd':mk[2][n]})
        new=x<30 and (last is None or n-last>13)
        if x<30: last=n
        if not new: continue
        put('plain',n,x)
        if mk[0][n]: put('mkt200',n,x)
        if mk[2][n]>-.1: put('mkt10',n,x)
        if mk[2][n]>-.2: put('mkt20',n,x)
        f=lambda g:next((k for k in range(n,min(n+27,len(w))) if g(k)),None)
        for nm,k in(('back30',f(lambda k:rs[k]>30)),('back40',f(lambda k:rs[k]>40)),('avg10',f(lambda k:W[k]>m10[k])),('mktup',f(lambda k:mk[1][k]))):
            if k is not None: put(nm,k,x)
            if nm=='avg10' and k is not None and mk[0][k]: put('avg10+200',k,x)
        for g in(0,4,8):
            if n+g<len(w): put('thirds',n+g,x,(u,n))
A=pd.DataFrame(rows); C0=pd.DataFrame(ctl); cut=pd.Timestamp('2017-01-01'); P=lambda x:f'{100*x:.0f}%'
def merge(d):   # three parts are one trade
    g=d.groupby('part',sort=False); o=g[['end','half','t0.5','t1','top','low']].mean(); o['d']=g.d.min(); o['hit1']=g.hit1.mean(); o['day1']=g.day1.median(); o['pre1']=g.pre1.median(); o['low_day']=g.low_day.median(); o['top_day']=g.top_day.median(); o['rsi']=g.rsi.first(); return o.reset_index(drop=True)
def cap(d): d=d.sort_values(['d','rsi']); return d[d.groupby(d.d.dt.to_period('M')).cumcount()<2]
def ci(d,k='half'):
    g=d.groupby(d.d.dt.to_period('Q'))[k].agg(['sum','count']).values; o=[]
    for _ in range(3000): q=g[G.integers(0,len(g),len(g))]; o.append(q[:,0].sum()/q[:,1].sum())
    return np.percentile(o,[2.5,97.5])
def row(n,d):
    if len(d)<10: return f'| {n} | {len(d)} |'
    lo,hi=ci(d); y=d.groupby(d.d.dt.year).half.agg(['sum','mean']); x=d.sort_values('d').half.cumsum().values; x=np.r_[0,x]; k=y['sum'].idxmin(); l=d[d.half<=0].half
    return f"| {n} | {len(d)} | {P((d.half>0).mean())} | {P(d.half.mean())} | {P(lo)}..{P(hi)} | {P(d.half.median())} | {P(l.mean())} | {P(d.hit1.mean())} | {d.day1.median():.0f} | {P(d.top.median())} (day {d.top_day.median():.0f}) | {P(d.low.median())} (day {d.low_day.median():.0f}) | {k}: {y['sum'][k]:.1f} | {(np.maximum.accumulate(x)-x).max():.1f} | {P(d.end.mean())} |"
H='| Condition | Trades | Win | Avg | 95% range | Median | Avg loser | Reached +100% | Median day | Median top | Median low | Worst year, stakes | Max drawdown, stakes | Avg held to end |\n|'+'---|'*14
A=A[A.v=='plain'].copy(); B1=pd.Series(BR).sort_index(); A['b']=A.wk.map(B1); C0['wk']=C0.d.map(lambda d:B1.index[B1.index.searchsorted(d)-1]); C0['b']=C0.wk.map(B1)
M=['# Are the profits only in market-wide sell-offs? (exploratory)','',H]
g=lambda d,a,b:d[(d.b>=a)&(d.b<=b)]
for t,f in(('all years',lambda d:d),('2007-2016',lambda d:d[d.d<cut]),('2017-2026',lambda d:d[d.d>=cut])):
    for n,a,b in(('1-2 stocks',1,2),('3-7',3,7),('8+',8,99)): M.append(row(f'{n}, {t}',g(f(A),a,b)))
M+=['','Separate sell-offs with 8+ (new signals, average half rule, low = median lowest value): ']
x=g(A,8,99).sort_values('wk'); ep=(x.wk.diff()>pd.Timedelta(days=91)).cumsum()
for _,e in x.groupby(ep): M.append(f"- {e.wk.min().date()} to {e.wk.max().date()}: {len(e)} trades, breadth up to {e.b.max()}, win {P((e.half>0).mean())}, avg {P(e.half.mean())}, reached +100% {P(e.hit1.mean())} median day {e.day1.median():.0f}, low {P(e.low.median())}")
M+=['','Any stock bought in those weeks, whatever its own RSI: '+'; '.join(f"{n}: {len(d)} trades, win {P((d.half>0).mean())}, avg {P(d.half.mean())}" for n,d in(('0',g(C0,0,0)),('1-2',g(C0,1,2)),('3-7',g(C0,3,7)),('8+',g(C0,8,99))))]
z=[]; rngs=np.random.default_rng(1); mo=A.d.dt.to_period('M')
for _ in range(500): y=A.sample(frac=1,random_state=int(rngs.integers(1e9))); y=y[y.groupby(y.d.dt.to_period('M')).cumcount()<2]; z.append((y.half.mean(),(y.half>0).mean()))
z=np.array(z); M+=['',f"Two random signals a month: {len(y)} trades, avg {P(z[:,0].mean())} (5%..95% of draws {P(np.quantile(z[:,0],.05))}..{P(np.quantile(z[:,0],.95))}), win {P(z[:,1].mean())}"]
z=[]; Z8=g(A,8,99)
for _ in range(500): y=Z8.sample(frac=1,random_state=int(rngs.integers(1e9))); y=y[y.groupby(y.d.dt.to_period('M')).cumcount()<2]; z.append((y.half.mean(),(y.half>0).mean(),y.half.cumsum().min()))
z=np.array(z); M+=[f"Two random signals a month, only at breadth 8+: {len(y)} trades, avg {P(z[:,0].mean())} (5%..95% {P(np.quantile(z[:,0],.05))}..{P(np.quantile(z[:,0],.95))}), win {P(z[:,1].mean())}"]
zs=get('SPY'); c=zs.Close.dropna(); zs=zs.loc[c.index]; r=np.log(c).diff(); v=((.5*r.rolling(252).std()+.5*r.rolling(60).std())*252**.5).clip(lower=.15); X=(c.index.values,c.values,v.values,rf.reindex(c.index).ffill().fillna(0).values,(zs['Dividends'].rolling(252).sum()/c).fillna(0).values)
M+=['','## SPY one-year call, first week breadth reaches 8','','| Week | Breadth | Top (day) | Low (day) | +100% day | Half rule | End |','|---|---|---|---|---|---|---|']; last=None; o=[]
for k,(t,b) in enumerate(B1.items()):
    if b<8 or t<pd.Timestamp('2007-01-01'): continue
    if last is None or k-last>13:
        i=int(c.index.searchsorted(t+pd.Timedelta(days=1))); q=trade(X,i) if i<len(c) else None
        if q: o.append(q); M.append(f"| {t.date()} | {b} | {P(q['top'])} ({q['top_day']}) | {P(q['low'])} ({q['low_day']}) | {q['day1']} | {P(q['half'])} | {P(q['end'])} |")
        else: M.append(f"| {t.date()} | {b} | not finished |")
    last=k
bs0=[trade(X,i) for i in range(int(c.index.searchsorted(pd.Timestamp('2007-01-01'))),len(c),5)]; bs0=pd.DataFrame([q for q in bs0 if q]); o=pd.DataFrame(o)
M+=['',f"SPY at those weeks: {len(o)}, win {P((o.half>0).mean())}, avg half rule {P(o.half.mean())}, reached +100% {P(o.hit1.mean())}. SPY any week: win {P((bs0.half>0).mean())}, avg {P(bs0.half.mean())}, reached +100% {P(bs0.hit1.mean())}"]
M+=['','Latest breadth: '+', '.join(f'{t.date()} {b}' for t,b in B1.tail(6).items())]
open('research/classics/leaps3.md','w').write('\n'.join(M)); print('\n'.join(M))
