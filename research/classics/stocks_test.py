"""Same frozen rule on companies: close above the 200-day average and RSI(2) < 10, buy at the close, sell next open.
Rules fixed before the run (2026-12-29). Stock part: Yahoo full history, cost 0.04%. Excess = minus the same stock's average
night in the same period. p-values use one average per calendar date (stocks fall together). Split 2013.
Contract part: last 2 years, nearest listed expiry after the signal day, strike nearest the 15:45 price, buy 15:55 bar open,
sell 09:35-09:45 bar open, slippage max($0.03, 1.5% of price) each side, $1.30 commission. Comparison = every tenth day.
Earnings nights are included; nights with an overnight stock move above 6% are also reported apart.
The list is today's large names, so stock averages carry survivorship bias; the excess column reduces it."""
import os,math,time,numpy as np,pandas as pd,requests,yfinance as yf
SY='AAPL MSFT NVDA AMZN GOOGL META TSLA AMD AVGO NFLX CRM ORCL ADBE INTC MU QCOM PLTR COIN UBER SHOP JPM BAC GS V MA UNH LLY JNJ XOM CVX WMT COST HD MCD DIS BA CAT GE KO PEP'.split()
KEY=os.environ['POLYGON_API_KEY'].strip(); S=requests.Session(); NY='America/New_York'; B='https://api.polygon.io'
def api(u,**q):
    for _ in range(12):
        r=S.get(u,params={**q,'apiKey':KEY},timeout=60)
        if r.status_code==429: time.sleep(20); continue
        return r.json()
    return {}
def bars(t,a,b):
    out=[];j=api(f'{B}/v2/aggs/ticker/{t}/range/5/minute/{a}/{b}',adjusted='false',sort='asc',limit=50000); out+=j.get('results') or []
    while j.get('next_url'): j=api(j['next_url']); out+=j.get('results') or []
    if not out: return pd.DataFrame()
    d=pd.DataFrame(out); d.index=pd.to_datetime(d.t,unit='ms',utc=True).dt.tz_convert(NY); return d
def wild(x,n): return x.ewm(alpha=1/n,adjust=False).mean()
def pv(x): return 1. if len(x)<20 else .5*math.erfc(x.mean()/(x.std(ddof=1)/len(x)**.5)/2**.5)
ST=[];OP=[]; end=pd.Timestamp.now(NY).normalize()-pd.Timedelta(days=1); start=end-pd.DateOffset(years=2)+pd.Timedelta(days=3)
for s in SY:
    d=yf.download(s,period='max',auto_adjust=True,progress=False); d.columns=[c[0] if isinstance(c,tuple) else c for c in d.columns]; d=d.dropna(); d=d[d.Volume>0]
    d=d[d.index>='1995-01-01']; c,o=d.Close,d.Open; x=c.diff(); up,dn=wild(x.clip(lower=0),2),wild(-x.clip(upper=0),2); rsi=100*up/(up+dn)
    sig=(c>c.rolling(200).mean())&(rsi<10); nt=o.shift(-1)/c-1; post=d.index>='2013-01-01'
    for m in(False,True):
        w=post==m; mu=nt[w].iloc[200 if not m else 0:].mean(); q=nt[w&sig].dropna()
        ST+=[dict(sym=s,date=i,hold=m,r=100*v-.04,ex=100*(v-mu)-.04) for i,v in q.items()]
    u=[];a=start
    while a<end:
        b=min(a+pd.Timedelta(days=60),end); u.append(bars(s,a.date(),b.date())); a=b+pd.Timedelta(days=1)
    u=pd.concat([z for z in u if len(z)]); hm=u.index.strftime('%H:%M'); f=lambda t,k:(lambda z:pd.Series(z[k].values,index=z.index.date))(u[hm==t])
    p=f('15:45','c'); pe=f('15:55','c'); D=[i.date() for i in d.index]
    for i in range(210,len(c)-1):
        t=D[i]
        if t not in p.index or t not in pe.index: continue
        z=c.iloc[i-209:i+1].copy(); z.iloc[-1]*=p[t]/pe[t]; y=z.diff(); a1,b1=wild(y.clip(lower=0),2).iloc[-1],wild(-y.clip(upper=0),2).iloc[-1]
        g=bool(z.iloc[-1]>z.iloc[-200:].mean() and 100*a1/(a1+b1)<10) if a1+b1>0 else False; rnd=i%10==0
        if not(g or rnd): continue
        P=p[t]; j=api(f'{B}/v3/reference/options/contracts',underlying_ticker=s,contract_type='call',as_of=str(t),**{'expiration_date.gte':str(D[i+1]),'expiration_date.lte':str(t+pd.Timedelta(days=9)),'strike_price.gte':round(P*.96,2),'strike_price.lte':round(P*1.04,2)},limit=1000).get('results') or []
        if not j: OP.append(dict(sym=s,date=t,sig=g,rnd=rnd,why='no contract')); continue
        e0=min(k['expiration_date'] for k in j); k=min((k for k in j if k['expiration_date']==e0),key=lambda k:abs(k['strike_price']-P)); q=bars(k['ticker'],t,D[i+1])
        if q.empty: OP.append(dict(sym=s,date=t,sig=g,rnd=rnd,why='no trades')); continue
        h=q.index.strftime('%H:%M'); dd=np.array([v.date() for v in q.index]); en=q[(dd==t)&(h=='15:55')]; xx=q[(dd==D[i+1])&(h>='09:35')&(h<='09:45')]
        if en.empty or xx.empty: OP.append(dict(sym=s,date=t,sig=g,rnd=rnd,why='no price')); continue
        e,v=float(en.o.iloc[0]),float(xx.o.iloc[0]); sl=lambda w:max(.03,.015*w); cost=e+sl(e); got=max(v-sl(v),0)
        OP.append(dict(sym=s,date=t,sig=g,rnd=rnd,why='',dte=(pd.Timestamp(e0).date()-t).days,e=cost,x=got,pnl=100*(got-cost)-1.3,pct=100*(got-cost)/cost-1.3/cost,mv=100*(o.iloc[i+1]/c.iloc[i]-1)))
    print(s,len(ST),len(OP),flush=True)
st=pd.DataFrame(ST); op=pd.DataFrame(OP); op.to_csv('research/classics/stocks_contracts.csv',index=False)
M=['# Dip rule on 40 companies, one night','','## Stock','','| Group | Period | Signals | Win | Avg % | Excess % | p (by date) |','|'+'---|'*7]
for m in(False,True):
    q=st[st.hold==m]; M.append(f"| All | {'2013+' if m else 'before 2013'} | {len(q)} | {100*(q.r>0).mean():.0f}% | {q.r.mean():.3f} | {q.ex.mean():.3f} | {pv(q.groupby('date').ex.mean()):.4f} |")
M+=['','| Company | n before | excess before | n after | win after | avg after | excess after | p after |','|'+'---|'*8]
for s in SY:
    a,b=[st[(st.sym==s)&(st.hold==m)] for m in(False,True)]; M.append(f"| {s} | {len(a)} | {a.ex.mean():.3f} | {len(b)} | {100*(b.r>0).mean():.0f}% | {b.r.mean():.3f} | {b.ex.mean():.3f} | {pv(b.ex):.3f} |")
M+=['','## Real contracts','',f"Skipped: {op[op.why!=''].groupby(['sig','why']).size().to_dict()}",'','| Group | Trades | Dates | Win | Avg $ | Avg % | Low 95% of avg % (by date) | Half 1 % | Half 2 % | Without best 5% | Avg price $ |','|'+'---|'*11]
z=op[op.why==''].sort_values('date'); G=np.random.default_rng(3)
def row(n,q):
    if len(q)<10: return
    g=q.groupby('date').pct.agg(['sum','count']).values; ix=G.integers(0,len(g),(4000,len(g))); lo=np.percentile(g[ix,0].sum(1)/g[ix,1].sum(1),2.5); md=q.date.iloc[len(q)//2]; w=np.sort(q.pct)[:-max(1,round(.05*len(q)))].mean()
    M.append(f"| {n} | {len(q)} | {len(g)} | {100*(q.pnl>0).mean():.0f}% | {q.pnl.mean():.1f} | {q.pct.mean():.1f} | {lo:.1f} | {q[q.date<md].pct.mean():.1f} | {q[q.date>=md].pct.mean():.1f} | {w:.1f} | {100*q.e.mean():.0f} |")
s1=z[z.sig]; r1=z[z.rnd]
row('Signal',s1); row('Comparison days',r1); row('Signal, no move above 6%',s1[s1.mv.abs()<=6]); row('Comparison, no move above 6%',r1[r1.mv.abs()<=6])
for a,b in((1,1),(2,4),(5,9)): row(f'Signal, {a}-{b} days left',s1[s1.dte.between(a,b)]); row(f'Comparison, {a}-{b} days left',r1[r1.dte.between(a,b)])
row('Signal, contract up to $300',s1[s1.e<=3])
for s in SY: row(s,s1[s1.sym==s])
open('research/classics/stocks.md','w').write('\n'.join(M)); print('\n'.join(M))
