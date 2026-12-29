"""One-year at-the-money calls on ETFs (2026-12-30): SPY QQQ QQQM SMH. Entries: first week in which 8+ of the 80 large companies have weekly RSI<30
(red), 8+ below 33 (yellow), 5+ below 30 (white), none in the previous 13 weeks; and the ETF's own weekly RSI below 30/35/40. Compared with
buying every week. Real contracts: the April 2025 entry and today's prices for cost."""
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


LV=(25,30,33,35,40); BR={k:{} for k in LV}; rows=[]; wks=[]; used=0
for u in U:
    z=get(MAP.get(u,u)) if '?' not in MAP.get(u,u) else None
    if z is None or len(z)<800 or z.index[0]>pd.Timestamp('2006-12-31'): continue
    used+=1; c=z.Close.dropna(); z=z.loc[c.index]; r=np.log(c).diff(); v=((.5*r.rolling(252).std()+.5*r.rolling(60).std())*252**.5).clip(lower=.15)
    q=(z['Dividends'].rolling(252).sum()/c).clip(upper=.12).fillna(0); X=(c.index.values,c.values,v.values,rf.reindex(c.index).ffill().fillna(0).values,q.values)
    w=c.resample('W-FRI').last().dropna(); rs=rsi(w).values; last={k:None for k in LV}
    for n in range(len(w)):
        x=rs[n]
        if not x==x: continue
        t=None; go=w.index[n]>=pd.Timestamp('2007-01-01')
        for k in LV:
            BR[k][w.index[n]]=BR[k].get(w.index[n],0)+(x<k)
            if x>=k: continue
            new=last[k] is None or n-last[k]>13; last[k]=n
            if False:
                if t is None:
                    i=int(c.index.searchsorted(w.index[n]+pd.Timedelta(days=1))); t=(trade(X,i) if i<len(c) else None) or 0
                if t: rows.append({**t,'s':u,'wk':w.index[n],'k':k,'new':new})

BR={k:pd.Series(b).sort_index() for k,b in BR.items()}; P=lambda x:'-' if x!=x else f'{100*x:.0f}%'
def first(m):
    o=[]; last=None
    for n,(t,x) in enumerate(m.items()):
        if x:
            if (last is None or n-last>13) and t>=pd.Timestamp('2007-01-01'): o.append(t)
            last=n
    return o
SG={'red: 8+ below 30':first(BR[30]>=8),'yellow: 8+ below 33':first(BR[33]>=8),'white: 5+ below 30':first(BR[30]>=5)}
M=['# One-year calls on ETFs','','| ETF | Entry | Signals | Win | Avg half rule | Reached +100% | Median day | Median top (day) | Median low (day) | Premium % | ETF up 11 months later | ETF avg |','|'+'---|'*12]; det=[]
for u in('SPY','QQQ','SMH','QQQM'):
    z=get(u); c=z.Close.dropna(); z=z.loc[c.index]; r=np.log(c).diff(); v=((.5*r.rolling(252).std()+.5*r.rolling(60).std())*252**.5).clip(lower=.12)
    q=(z['Dividends'].rolling(252).sum()/c).clip(upper=.12).fillna(0); X=(c.index.values,c.values,v.values,rf.reindex(c.index).ffill().fillna(0).values,q.values); w=c.resample('W-FRI').last().dropna(); rs=rsi(w)
    def tr(t):
        i=int(c.index.searchsorted(t+pd.Timedelta(days=1))); return trade(X,i) if i<len(c) else None
    S1={**SG,**{f'own RSI below {k}':first(rs<k) for k in(30,35,40)}}
    S1['any week']=[t for t in w.index if t>=pd.Timestamp('2007-01-01')]
    for n,T in S1.items():
        d=pd.DataFrame([{**x,'w':t} for t in T if (x:=tr(t)) and x['prem']==x['prem']])
        if not len(d): M.append(f'| {u} | {n} | 0 |'); continue
        M.append(f"| {u} | {n} | {len(d)} | {P((d.half>0).mean())} | {P(d.half.mean())} | {P(d.hit1.mean())} | {d.day1.median():.0f} | {P(d.top.median())} ({d.top_day.median():.0f}) | {P(d.low.median())} ({d.low_day.median():.0f}) | {P(d.prem.mean())} | {P((d.stock>0).mean())} | {P(d.stock.mean())} |")
        if n!='any week' and u!='QQQM': det.append(f"- {u}, {n}: "+'; '.join(f'{a.date()} {P(b)}' for a,b in zip(d.w,d.half)))
    print(u,c.index[0],len(c),flush=True)
M+=['','## Each signal (half rule)','']+det
M+=['','## Real contracts','','| ETF | Entry | Expiry | Strike | Price | Premium $ | Premium % | Top (day) | Low (day) | +100% day | Half rule |','|'+'---|'*11]
import datetime as dtm
for u in('SPY','QQQ','QQQM','SMH'):
    for d in(dtm.date(2025,4,7),end.date()-dtm.timedelta(days=1)):
        try:
            t=pd.Timestamp(d); px=day(u,d-dtm.timedelta(days=5),d); d=px.index[-1]; S0=px.iloc[-1]; t=pd.Timestamp(d)
            k=api(f'{B}/v3/reference/options/contracts',underlying_ticker=u,contract_type='call',as_of=str(d),limit=1000,**{'expiration_date.gte':str((t+pd.Timedelta(days=300)).date()),'expiration_date.lte':str((t+pd.Timedelta(days=430)).date()),'strike_price.gte':S0*.97,'strike_price.lte':S0*1.03}).get('results') or []
            k=sorted(k,key=lambda q:(abs((pd.Timestamp(q['expiration_date'])-t).days-365)//20,abs(q['strike_price']-S0))); y=None
            for q in k[:12]:
                y=day(q['ticker'],d-dtm.timedelta(days=0 if d.year==2025 else 6),end.date())
                if len(y): break
            if y is None or not len(y): M.append(f'| {u} | {d} | none traded ({len(k)} listed) |'); continue
            p=y.iloc[0] if d.year==2025 else y.iloc[-1]; line=f"| {u} | {d} | {q['expiration_date']} | {q['strike_price']} | {S0:.2f} | {100*p:.0f} | {P(p/S0)} |"
            if d.year==2025:
                E=pd.Timestamp(q['expiration_date'])-pd.Timedelta(days=30); y=y[[pd.Timestamp(a)<=E for a in y.index]]; g=y.iloc[1:]*.97/(p*1.03)-1; o=stats(np.array([(a-d).days for a in g.index]),g.values); line+=f" {P(o['top'])} ({o['top_day']}) | {P(o['low'])} ({o['low_day']}) | {o['day1']} | {P(o['half'])} |"
            M.append(line)
        except Exception as e: M.append(f'| {u} | {d} | error {e} |')
open('research/classics/leaps6.md','w').write('\n'.join(M)); print('\n'.join(M))
