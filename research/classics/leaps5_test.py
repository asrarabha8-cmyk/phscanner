"""Looser conditions for the panic one-year call (2026-12-30). Weekly RSI below 25/30/33/35/40, against how many of the 80 stocks are below that
same level in the same week. A trade = first week a stock is below the level (none in the previous 13 weeks). Also the ladder proposed after
leaps4: one third of the money at 8 stocks, one third at 11, one third at 16 (RSI 30), each third spread over all stocks below 30 that week."""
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
            if go and (new or k==30):
                if t is None:
                    i=int(c.index.searchsorted(w.index[n]+pd.Timedelta(days=1))); t=(trade(X,i) if i<len(c) else None) or 0
                if t: rows.append({**t,'s':u,'wk':w.index[n],'k':k,'new':new})
A=pd.DataFrame(rows); BR={k:pd.Series(b).sort_index() for k,b in BR.items()}; A['b']=[BR[k][w] for k,w in zip(A.k,A.wk)]; cut=pd.Timestamp('2017-01-01'); P=lambda x:f'{100*x:.0f}%'
def ci(d,k='half'):
    g=d.groupby(d.d.dt.to_period('Q'))[k].agg(['sum','count']).values; o=[]
    for _ in range(2000): q=g[G.integers(0,len(g),len(g))]; o.append(q[:,0].sum()/q[:,1].sum())
    return np.percentile(o,[2.5,97.5])
H='| RSI below | At least | Trades | Separate waves | Losing waves | Win | Avg | 95% range | 2007-2016 | 2017-2026 | Reached +100% | Median day | Median top (day) | Median low (day) | Avg of wave averages |\n|'+'---|'*15
def ln(k,n,d):
    if len(d)<10: return f'| {k} | {n} | {len(d)} |'
    d=d.sort_values('wk'); e=(d.wk.diff()>pd.Timedelta(days=91)).cumsum(); m=d.groupby(e).half.mean(); lo,hi=ci(d)
    return f"| {k} | {n} | {len(d)} | {len(m)} | {(m<=0).sum()} | {P((d.half>0).mean())} | {P(d.half.mean())} | {P(lo)}..{P(hi)} | {P(d[d.d<cut].half.mean())} | {P(d[d.d>=cut].half.mean())} | {P(d.hit1.mean())} | {d.day1.median():.0f} | {P(d.top.median())} ({d.top_day.median():.0f}) | {P(d.low.median())} ({d.low_day.median():.0f}) | {P(m.mean())} |"
N=A[A.new]
M=[f'# Looser conditions ({used} stocks)','',H]+[ln(k,b,N[(N.k==k)&(N.b>=b)]) for k in LV for b in(1,5,8,12,16,20,30)]
M+=['','## Only the extra trades that loosening adds (breadth of RSI 30 still under 8)','',H]
b30=BR[30]; N=N.assign(b30=N.wk.map(b30))
for k,b in((33,8),(33,12),(35,8),(35,12),(35,16),(35,20),(40,20),(40,30)): M.append(ln(k,b,N[(N.k==k)&(N.b>=b)&(N.b30<8)]))
# ladder
T=A[A.k==30]; W=T.groupby('wk').agg(half=('half','mean'),end=('end','mean'),low=('low','mean'),n=('half','size')); wk=b30[b30>=8].index; wk=[w for w in wk if w>=pd.Timestamp('2007-01-01') and w in W.index]
ep=[]; 
for w in wk:
    if not ep or w-ep[-1][-1]>pd.Timedelta(days=91): ep.append([w])
    else: ep[-1].append(w)
M+=['','## Ladder by wave (result in % of the full budget)','','| Wave starts | Peak breadth | All at 8 | Third at 8 | Third at 11 | Third at 16 | Ladder total | Budget used | All at 11 | All at 16 | Thirds at start, +4, +8 weeks if any stock is still below 30 |','|'+'---|'*11]; tot=[]
for e in ep:
    f=lambda k:next((w for w in e if b30[w]>=k),None); g=[f(k) for k in(8,11,16)]; r=[W.half[x] if x is not None else None for x in g]; l=sum(x/3 for x in r if x is not None)
    ti=[]
    for m in(0,4,8):
        x=e[0]+pd.Timedelta(weeks=m); y=T[T.wk==x]; ti.append(y.half.mean() if len(y) else None)
    tl=[x for x in ti if x is not None]; tt=sum(x/3 for x in tl); tot.append((r[0],l,sum(x is not None for x in r)/3,r[1] if r[1] is not None else 0,r[2] if r[2] is not None else 0,tt)); q=lambda x:P(x) if x is not None else '-'
    M.append(f"| {e[0].date()} | {max(b30[w] for w in e)} | {q(r[0])} | {q(r[0])} ({g[0].date()}) | {q(r[1])} ({g[1].date() if g[1] is not None else ''}) | {q(r[2])} ({g[2].date() if g[2] is not None else ''}) | {q(l)} | {q(tot[-1][2])} | {q(r[1])} | {q(r[2])} | {q(tt)} |")
t=np.array(tot,float); M+=['',f"Average per wave: all at 8 {P(t[:,0].mean())}, ladder {P(t[:,1].mean())} of budget (= {P(t[:,1].sum()/t[:,2].sum())} of money used), all at 11 {P(t[:,3].sum()/max((t[:,3]!=0).sum(),1))}, all at 16 {P(t[:,4].sum()/max((t[:,4]!=0).sum(),1))}. Worst wave: all at 8 {P(t[:,0].min())}, ladder {P(t[:,1].min())}. Waves lost: all at 8 {(t[:,0]<=0).sum()}, ladder {(t[:,1]<=0).sum()} of {len(t)}"]
M+=['','Latest: '+'; '.join(f"{w.date()} "+', '.join(f'RSI<{k}: {BR[k].iloc[-j]}' for k in LV) for j,w in((2,b30.index[-2]),(1,b30.index[-1])))]
open('research/classics/leaps5.md','w').write('\n'.join(M)); print('\n'.join(M))
