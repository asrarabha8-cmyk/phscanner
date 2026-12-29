"""Video strategy: LuxAlgo Trendlines with Breaks (14, 1, ATR) + TRAMA (99) + RSI(14). Rules fixed before the run (2026-12-29).
Long: up-break signal while close > TRAMA, exit when RSI > 70. Short: mirror, exit when RSI < 30. No stop, as in the video.
Entry and exit at the next bar's open, one trade at a time, cost 0.02% per side. Comparison: same side and holding length, random start,
same symbol (200 draws per trade set). Open trades at the end are closed at the last price."""
import os,time,re,numpy as np,pandas as pd,requests,yfinance as yf
src=open('research/classics/stocks_test.py').read(); SY=re.search(r"SY='(.*?)'",src).group(1).split()
exec(src[src.index('KEY='):src.index('def wild')]); wild=lambda x,n:x.ewm(alpha=1/n,adjust=False).mean(); G=np.random.default_rng(5); L=14
def run(d):
    o,h,l,c=[d[k].values.astype(float) for k in('o','h','l','c')]; n=len(c); C=pd.Series(c); pc=np.r_[c[0],c[:-1]]
    a=wild(pd.Series(np.maximum(h-l,np.maximum(abs(h-pc),abs(l-pc)))),L).values/L; x=C.diff(); r=(100*wild(x.clip(lower=0),14)/wild(x.abs(),14)).values
    hh=pd.Series(h).rolling(99).max().diff()>0; ll=pd.Series(l).rolling(99).min().diff()<0; tc=((hh|ll).astype(float).rolling(99).mean()**2).fillna(0).values
    T=np.empty(n); T[0]=c[0]
    for i in range(1,n): T[i]=T[i-1]+tc[i]*(c[i]-T[i-1])
    up=lo=np.nan; su=sl=0; U=D=0; pos=0; out=[]
    for i in range(2*L,n-1):
        w=slice(i-2*L,i+1); ph=h[i-L]==h[w].max(); pl=l[i-L]==l[w].min(); U0,D0=U,D
        if ph: up,su=h[i-L],a[i]
        else: up-=su
        if pl: lo,sl=l[i-L],a[i]
        else: lo+=sl
        U=0 if ph else 1 if c[i]>up-su*L else U; D=0 if pl else 1 if c[i]<lo+sl*L else D
        if i<250: continue
        if pos and (r[i]>70 if pos>0 else r[i]<30 ): out.append((pos,e,i+1)); pos=0
        elif not pos:
            if U>U0 and c[i]>T[i]: pos,e=1,i+1
            elif D>D0 and c[i]<T[i]: pos,e=-1,i+1
    if pos: out.append((pos,e,n-1))
    R=[];Q=[]
    for s,b,x in out:
        g=100*s*(o[x]/o[b]-1)-.04; ad=100*((l[b:x+1].min()/o[b]-1) if s>0 else -(h[b:x+1].max()/o[b]-1)); R.append((s,g,ad,x-b))
        z=G.integers(250,max(251,n-(x-b)-1),50); Q.append((s,np.mean(100*s*(o[np.minimum(z+x-b,n-1)]/o[z]-1)-.04)))
    return R,Q
end=pd.Timestamp.now(NY).normalize()-pd.Timedelta(days=1); start=end-pd.DateOffset(years=2)+pd.Timedelta(days=3)
def yf_(s,**k):
    d=yf.download(s,auto_adjust=True,progress=False,**k); d.columns=[(c[0] if isinstance(c,tuple) else c)[0].lower() if (c[0] if isinstance(c,tuple) else c)!='Volume' else 'v' for c in d.columns]; return d.dropna()
def p5(s):
    u=[];a=start
    while a<end: b=min(a+pd.Timedelta(days=60),end); u.append(bars(s,a.date(),b.date())); a=b+pd.Timedelta(days=1)
    d=pd.concat([z for z in u if len(z)]); return d[~d.index.duplicated()].between_time('09:30','15:59')
BM=['SPY','QQQ','BTC-USD']; M=['# Video strategy: trendline break + TRAMA + RSI','','| Bars | Group | Side | Trades | Win | Avg % | Random same length % | Difference | 95% low | 95% high | Median hold (bars) | Avg worst dip % | Worst trade % |','|'+'---|'*13]
def add(tf,g,E):
    for sd,nm in((1,'long'),(-1,'short'),(0,'both')):
        z=[(a,b) for a,b in E if sd in(0,a[0])]
        if len(z)<8: continue
        x=np.array([a[1] for a,_ in z]); q=np.array([b[1] for _,b in z]); df=x-q; ci=np.percentile([G.choice(df,len(df)).mean() for _ in range(4000)],[2.5,97.5])
        M.append(f"| {tf} | {g} | {nm} | {len(x)} | {100*(x>0).mean():.0f}% | {x.mean():.2f} | {q.mean():.2f} | {df.mean():.2f} | {ci[0]:.2f} | {ci[1]:.2f} | {np.median([a[3] for a,_ in z]):.0f} | {np.mean([a[2] for a,_ in z]):.1f} | {x.min():.0f} |")
al=[]
for s in BM+SY:
    R,Q=run(yf_(s,start='2003-01-01')); E=list(zip(R,Q)); 
    if s in BM: add('Daily',s,E)
    else: al+=E
add('Daily','40 companies',al)
for tf in('1h','5m'):
    al=[]
    for s in('SPY','QQQ','NVDA','TSLA','AAPL','AMD'):
        d=p5(s) if tf=='5m' else yf_(s,period='720d',interval='1h'); R,Q=run(d); E=list(zip(R,Q)); al+=E
        if s in('SPY','QQQ'): add(tf,s,E)
    add(tf,'6 symbols',al)
open('research/classics/trama.md','w').write('\n'.join(M)); print('\n'.join(M))
