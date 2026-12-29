"""Real contract prices for the setups that passed classics_test.py. Rules fixed before the run (2026-12-29).
Signal uses the 15:50 New York price as today's close. Buy an at-the-money call at the 15:55 bar open + $0.02.
Contracts: expiring the next session (1DTE) and the second session (2DTE). Exits: next open 9:35 bar open, next close
15:50 bar open, second close 15:50 bar open (2DTE only); minus $0.02 and $1.30 commission per contract. No stop.
PASS: average > 0 with bootstrap 95% low > 0, both halves positive, positive without the best 5% of trades."""
import os,time,json,numpy as np,pandas as pd,requests,yfinance as yf
KEY=os.environ['POLYGON_API_KEY'].strip(); S=requests.Session(); NY='America/New_York'; last=[0]
def bars(t,a,b):
    out=[]; url=f'https://api.polygon.io/v2/aggs/ticker/{t}/range/5/minute/{a}/{b}?adjusted=false&sort=asc&limit=50000'
    while url:
        for k in range(12):
            r=S.get(url,params={'apiKey':KEY},timeout=60)
            if r.status_code==429: time.sleep(20); continue
            break
        j=r.json()
        if r.status_code!=200: print('ERR',r.status_code,t,str(j)[:120]); return pd.DataFrame()
        out+=j.get('results') or []; url=j.get('next_url')
    if not out: return pd.DataFrame()
    d=pd.DataFrame(out); d.index=pd.to_datetime(d.t,unit='ms',utc=True).dt.tz_convert(NY); return d
def wild(x,n): return x.ewm(alpha=1/n,adjust=False).mean()
rows=[]; end=pd.Timestamp.now(NY).normalize()-pd.Timedelta(days=1); start=end-pd.DateOffset(years=2)+pd.Timedelta(days=3); T0=time.time()
for s in('SPY','QQQ'):
    d=yf.download(s,start='2022-06-01',auto_adjust=False,progress=False); d.columns=[c[0] if isinstance(c,tuple) else c for c in d.columns]
    u=[]; a=start
    while a<end:
        b=min(a+pd.Timedelta(days=60),end); u.append(bars(s,a.date(),b.date())); a=b+pd.Timedelta(days=1)
    u=pd.concat(u); p50=u[u.index.strftime('%H:%M')=='15:45'].c; p50.index=p50.index.date
    c=d.Close; days=[x.date() for x in d.index]
    for i in range(210,len(c)-2):
        D=days[i]
        if D not in p50.index: continue          # early closes are skipped too
        z=c.iloc[:i+1].copy(); z.iloc[-1]=p50[D]; x=z.diff(); up,dn=wild(x.clip(lower=0),2).iloc[-1],wild(-x.clip(upper=0),2).iloc[-1]; rsi=100*up/(up+dn)
        px=z.iloc[-1]; bull=px>z.iloc[-200:].mean(); sig={'RSI2<10':bull and rsi<10,'Double 7':bull and px<=z.iloc[-7:].min(),'3 lower closes':bull and (x.iloc[-3:]<0).all(),'Turnaround Tuesday':D.weekday()==0 and x.iloc[-1]<0}
        rnd=(i%10==0)                                # plain comparison days: every tenth session
        if not any(sig.values()) and not rnd: continue
        for n in(1,2):
            X=days[i+n]; k=round(px); t=f"O:{s}{X:%y%m%d}C{int(k*1000):08d}"; o=bars(t,D,X)
            if o.empty: rows.append(dict(sym=s,date=str(D),dte=n,miss=1)); continue
            hm=o.index.strftime('%H:%M'); dd=np.array([q.date() for q in o.index])
            f=lambda day,lo,hi:(lambda q:float(q.o.iloc[0]) if len(q) else np.nan)(o[(dd==day)&(hm>=lo)&(hm<=hi)])
            e=f(D,'15:55','15:55')
            r=dict(sym=s,date=str(D),dte=n,miss=0,k=k,e=e+.02,rnd=rnd,**{q:bool(v) for q,v in sig.items()})
            r['next open']=f(days[i+1],'09:35','09:45'); r['next close']=f(days[i+1],'15:50','15:59')
            r['second close']=f(days[i+2],'15:50','15:59') if n==2 else np.nan
            rows.append(r)
    print(s,len(rows),round(time.time()-T0),flush=True)
df=pd.DataFrame(rows); df.to_csv('research/classics/contracts_trades.csv',index=False)
g=np.random.default_rng(3); M=['# Classic dip setups with real call contracts','',f"{df.date.min()} to {df.date.max()}. Missing contracts: {int(df.miss.sum())} of {len(df)}. $ per one contract after costs.",'','| Setup | Symbol | Contract | Exit | Trades | Win | Avg $ | Low 95% | Total $ | Avg % | Half 1 | Half 2 | Without best 5% | Max DD | Avg price $ | Verdict |','|'+'---|'*16]
df=df[(df.miss==0)&df.e.notna()].copy()
df['Any of the four']=df[['RSI2<10','Double 7','3 lower closes','Turnaround Tuesday']].any(axis=1); df['Every tenth day (comparison)']=df.rnd
for k in['Any of the four','RSI2<10','Double 7','3 lower closes','Turnaround Tuesday','Every tenth day (comparison)']:
    for s in('SPY','QQQ'):
        for n,E in((1,('next open','next close')),(2,('next open','next close','second close'))):
            for ex in E:
                q=df[(df.sym==s)&(df.dte==n)&df[k].astype(bool)].copy(); q[ex]=q[ex].fillna(0 if ex!='next open' else np.nan); q=q[q[ex].notna()].sort_values('date')
                if len(q)<5: continue
                x=(np.maximum(q[ex]-.02,0)-q.e).values*100-1.3; lo=np.percentile([g.choice(x,len(x)).mean() for _ in range(4000)],2.5); h=len(x)//2; w=np.sort(x)[:-max(1,round(.05*len(x)))].mean(); cu=np.r_[0,np.cumsum(x)]; dd=(np.maximum.accumulate(cu)-cu).max()
                ok=lo>0 and x[:h].mean()>0 and x[h:].mean()>0 and w>0
                M.append(f"| {k} | {s} | {n}DTE | {ex} | {len(x)} | {100*(x>0).mean():.0f}% | {x.mean():.1f} | {lo:.1f} | {x.sum():.0f} | {100*(x/(q.e.values*100)).mean():.1f}% | {x[:h].mean():.1f} | {x[h:].mean():.1f} | {w:.1f} | {dd:.0f} | {100*q.e.mean():.0f} | {'PASS' if ok else 'FAIL'} |")
open('research/classics/contracts.md','w').write('\n'.join(M)); print('\n'.join(M))
