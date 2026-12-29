"""Approximations of two protected dev_bot scripts from their public descriptions. Rules fixed before the run (2026-12-29).
GTZ: 5m bars regular hours, Supertrend(10,3) flip + 1H close vs 1H EMA50 (completed hours) + VWAP + RSI14 vs 50; entry next bar
open, stop 1.5 ATR, targets 1R and 2R, close at day end, one trade at a time, cost 0.01% per side. Comparison: random bars, same exits and side mix.
Swing Hunter: daily, latest confirmed swing low (10 bars each side) broken by 8% intraday for the first time, buy the close;
returns after 5/20/60 sessions minus SPY and minus the same stock's average. 40 of today's large names (survivorship helps it)."""
import os,time,numpy as np,pandas as pd,requests,yfinance as yf,re
src=open('research/classics/stocks_test.py').read(); SY=re.search(r"SY='(.*?)'",src).group(1).split()
exec(src[src.index('KEY='):src.index('def wild')]); wild=lambda x,n:x.ewm(alpha=1/n,adjust=False).mean(); G=np.random.default_rng(5)
M=['# dev_bot scripts, approximated','','## Gold Trade Zones style (5m, 2 years)','','| Symbol | Target | Trades | Win | Avg R | 95% low | 95% high | Random avg R |','|'+'---|'*8]
end=pd.Timestamp.now(NY).normalize()-pd.Timedelta(days=1); start=end-pd.DateOffset(years=2)+pd.Timedelta(days=3); allr={1:[],2:[]}; allq={1:[],2:[]}
for s in('SPY','QQQ','GLD','NVDA','TSLA','AAPL'):
    u=[];a=start
    while a<end: b=min(a+pd.Timedelta(days=60),end); u.append(bars(s,a.date(),b.date())); a=b+pd.Timedelta(days=1)
    d=pd.concat([z for z in u if len(z)]); d=d[~d.index.duplicated()].between_time('09:30','15:59')
    o,h,l,c=[d[k].values for k in'ohlc']; n=len(c); pc=np.r_[c[0],c[:-1]]; atr=wild(pd.Series(np.maximum(h-l,np.maximum(abs(h-pc),abs(l-pc)))),10).values
    m=(h+l)/2; ub=m+3*atr; lb=m-3*atr; di=np.ones(n)
    for i in range(1,n):
        if not(ub[i]<ub[i-1] or c[i-1]>ub[i-1]): ub[i]=ub[i-1]
        if not(lb[i]>lb[i-1] or c[i-1]<lb[i-1]): lb[i]=lb[i-1]
        di[i]=1 if c[i]>ub[i-1] else -1 if c[i]<lb[i-1] else di[i-1]
    day=d.index.normalize(); g=pd.Series(day,index=d.index); tp=(d.h+d.l+d.c)/3; vw=((tp*d.v).groupby(day.values).cumsum()/d.v.groupby(day.values).cumsum()).values
    x=d.c.diff(); rs=(100*wild(x.clip(lower=0),14)/wild(x.abs(),14)).values
    H=d.c.resample('60min',offset='30min').last().dropna(); tr=np.sign(H-H.ewm(span=50,adjust=False).mean()); tr.index=tr.index+pd.Timedelta(minutes=60); tr=tr.reindex(d.index+pd.Timedelta(minutes=5),method='ffill').values
    dn=day.asi8 if hasattr(day,'asi8') else day.values.astype('int64'); last=np.r_[np.nonzero(np.diff(dn))[0],n-1]; eod=last[np.searchsorted(last,np.arange(n))]
    def go(i,sd,T):
        e=o[i+1]; r=1.5*atr[i]
        for k in range(i+1,eod[i]+1):
            if(l[k]<=e-r if sd>0 else h[k]>=e+r): return -1-.0002*e/r,k
            if(h[k]>=e+T*r if sd>0 else l[k]<=e-T*r): return T-.0002*e/r,k
        return sd*(c[eod[i]]-e)/r-.0002*e/r,eod[i]
    for T in(1,2):
        R=[];Sd=[];busy=-1
        for i in range(600,n-1):
            if i<=busy or di[i]==di[i-1] or i+1>eod[i]: continue
            sd=di[i]
            if tr[i]!=sd or sd*(c[i]-vw[i])<=0 or sd*(rs[i]-50)<=0: continue
            r,busy=go(i,sd,T); R.append(r); Sd.append(sd)
        R=np.array(R); Q=[]
        while len(Q)<5000:
            i=G.integers(600,n-2)
            if i+1<=eod[i]: Q.append(go(i,G.choice(Sd),T)[0])
        ci=np.percentile([G.choice(R,len(R)).mean() for _ in range(3000)],[2.5,97.5]); allr[T]+=list(R); allq[T]+=Q
        M.append(f"| {s} | {T}R | {len(R)} | {100*(R>0).mean():.0f}% | {R.mean():.3f} | {ci[0]:.3f} | {ci[1]:.3f} | {np.mean(Q):.3f} |")
for T in(1,2):
    R=np.array(allr[T]); ci=np.percentile([G.choice(R,len(R)).mean() for _ in range(3000)],[2.5,97.5]); M.append(f"| ALL | {T}R | {len(R)} | {100*(R>0).mean():.0f}% | {R.mean():.3f} | {ci[0]:.3f} | {ci[1]:.3f} | {np.mean(allq[T]):.3f} |")
M+=['','## Swing Hunter style (daily)','','| Period | Hold | Signals | Win | Avg % | Minus SPY % | Minus own average % | 95% low (by month) | 95% high | Worst % |','|'+'---|'*10]
def get(s):
    d=yf.download(s,start='2003-01-01',auto_adjust=True,progress=False); d.columns=[c[0] if isinstance(c,tuple) else c for c in d.columns]; return d.dropna()
sp=get('SPY').Close; T=[]
for s in SY:
    d=get(s); l,c=d.Low.values,d.Close; n=len(c); lv=None; q=sp.reindex(d.index).ffill()
    for i in range(20,n):
        j=i-10
        if l[j]==l[j-10:i+1].min(): lv=l[j]
        elif lv and l[i]<=lv*.92:
            r=dict(sym=s,date=d.index[i])
            for k in(5,20,60):
                if i+k<n: v=100*(c.iloc[i+k]/c.iloc[i]-1); r[k]=v; r[f'm{k}']=v-100*(q.iloc[i+k]/q.iloc[i]-1); r[f'o{k}']=v-100*np.nanmean((c.shift(-k)/c-1).values)
            T.append(r); lv=None
t=pd.DataFrame(T)
for nm,w in(('2003-2014',t.date<'2015'),('2015+',t.date>='2015')):
    for k in(5,20,60):
        z=t[w&t[k].notna()]; b=z.groupby(z.date.dt.to_period('M'))[f'm{k}'].agg(['sum','count']).values; ix=G.integers(0,len(b),(4000,len(b))); ci=np.percentile(b[ix,0].sum(1)/b[ix,1].sum(1),[2.5,97.5])
        M.append(f"| {nm} | {k} days | {len(z)} | {100*(z[k]>0).mean():.0f}% | {z[k].mean():.2f} | {z[f'm{k}'].mean():.2f} | {z[f'o{k}'].mean():.2f} | {ci[0]:.2f} | {ci[1]:.2f} | {z[k].min():.0f} |")
open('research/classics/devbot.md','w').write('\n'.join(M)); print('\n'.join(M))
