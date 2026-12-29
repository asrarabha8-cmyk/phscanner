"""Highest value, lowest value and when each comes, for every earlier option strategy, with real contract prices of the last two years.
Fixed before the run (2026-12-30). Every strategy is compared with random entries that use the same kind of contract.
  night    one-night dip, SPY and QQQ: at-the-money call of the next session, bought 15:55, followed to 15:50 next day. Random: every other day.
  orb      SPY 0DTE opening range: range of 15 minutes under 0.8 of its 20-day average, first 5-minute close outside until 12:00, followed to 15:50.
           Random: the same clock times on other days, direction by coin.
  cardwell S&P hourly regime change: SPY contract of the first expiry 7+ days out, followed to expiry. Random hours, same direction mix.
  stocks   dip rule on 40 companies: nearest weekly call, followed to its expiry. Random: every tenth day.
  ema      weekly EMA 8 crossing above EMA 48: at-the-money call nearest 120 days, daily closes, followed to 20 days before expiry. Random weeks.
Values are bar closes less costs ($0.03 or 1.5% a side, 3% a side for ema). Exits: sell at +25/50/100/200% if reached, with or without a stop at
-50%, else at the end. The exit is chosen on entries before 2026 and judged on 2026."""
from concurrent.futures import ThreadPoolExecutor
src=open('research/classics/cheap_test.py').read(); exec(src[src.index('import re'):src.index('slip=lambda p')])
T1=lambda D,h,m:pd.Timestamp(D,tz=NY)+pd.Timedelta(hours=h,minutes=m); OUT=[]
def day(t,a,b):
    r=api(f'{B}/v2/aggs/ticker/{t}/range/1/day/{a}/{b}',adjusted='false',sort='asc',limit=5000).get('results') or []
    return pd.Series({pd.Timestamp(x['t'],unit='ms',tz='UTC').tz_convert(NY).date():x['c'] for x in r},dtype=float)
def ref(sym,cp,D,lo,hi,spot,w=.04): return api(f'{B}/v3/reference/options/contracts',underlying_ticker=sym,contract_type=cp,as_of=str(D),limit=1000,**{'expiration_date.gte':str(lo),'expiration_date.lte':str(hi),'strike_price.gte':round(spot*(1-w),2),'strike_price.lte':round(spot*(1+w),2)}).get('results') or []
def path(nm,sig,d,e,v,t,clock,pct=.015,fl=.03):
    """e entry price, v closes after entry, t elapsed time"""
    if not len(v): return None
    s=lambda x:np.maximum(fl,pct*x); en=e+s(e); g=(np.maximum(v-s(v),0)-en-.013)/en; a,b=int(g.argmax()),int(g.argmin()); r=dict(k=nm,sig=sig,d=d,cost=100*en,top=g[a],top_t=t[a],top_c=clock[a],low=g[b],low_t=t[b],low_c=clock[b],pre=min(g[:a+1].min(),0),low1=b<a,end=g[-1],T=t[-1])
    for x in(.25,.5,1,2):
        h=np.nonzero(g>=x)[0]; r[f'h{x}']=len(h)>0; r[f't{x}']=t[h[0]] if len(h) else np.nan
        for st in(0,.5):
            z=np.nonzero(g<=-st)[0] if st else []; i=h[0] if len(h) else 10**9; j=z[0] if len(z) else 10**9; r[f'x{x}_{st}']=g[min(i,j)] if min(i,j)<10**9 else g[-1]
    z=np.nonzero(g<=-.5)[0]; r['xnone_0.5']=g[z[0]] if len(z) else g[-1]; r['xnone_0']=g[-1]; return r
def buy(nm,sig,sym,cp,t1,lo,hi,spot,stop=None):
    try:
        D=t1.date(); ks=ref(sym,cp,D,lo,hi,spot)
        if not ks: return None
        E=min(k['expiration_date'] for k in ks); k=min((k for k in ks if k['expiration_date']==E),key=lambda k:abs(k['strike_price']-spot)); last=pd.Timestamp(E,tz=NY)+pd.Timedelta(hours=15,minutes=50); q=bars(k['ticker'],D,E)
        if q.empty: return None
        q=q.between_time('09:30','15:49'); a=q[(q.index>=t1)&(q.index<=t1+pd.Timedelta(minutes=15))]
        if a.empty: 
            q=bars(k['ticker'],D,E).between_time('09:30','15:59'); a=q[(q.index>=t1)&(q.index<=t1+pd.Timedelta(minutes=15))]
            if a.empty: return None
        w=q[(q.index>=t1+pd.Timedelta(minutes=5))&(q.index<last)]
        if nm=='night': w=w[w.index.date>D]; w=w[w.index>=T1(w.index[0].date(),9,35)] if len(w) else w
        if w.empty: return None
        u=sorted(set(f.index.date)); ix={x:i for i,x in enumerate(u)}; hrs=(w.index.hour+w.index.minute/60-9.5)
        t=np.array([(ix.get(x.date(),0)-ix[D])*6.5 for x in w.index])+hrs-(t1.hour+t1.minute/60-9.5)
        return path(nm,sig,t1,float(a.o.iloc[0]),w.c.values.astype(float),t,[x for x in w.index])
    except Exception as z: print(nm,sym,t1,type(z).__name__,z); return None
def go(jobs):
    with ThreadPoolExecutor(12) as ex: R=[r for r in ex.map(lambda j:buy(*j),jobs) if r]
    print(jobs[0][0],len(jobs),len(R),flush=True); OUT.extend(R)
# night
J=[]
for s in('SPY','QQQ'):
    dl=yf.download(s,start='2023-06-01',auto_adjust=False,progress=False); dl.columns=[c[0] if isinstance(c,tuple) else c for c in dl.columns]; c=dl.Close; D=[i.date() for i in dl.index]; g=f if s=='SPY' else load(s).between_time('09:30','15:59'); by={k:v for k,v in g.groupby(g.index.date)}
    for i in range(210,len(D)-1):
        d=by.get(D[i])
        if d is None or len(d)!=78: continue
        p=float(d.c.iloc[75]); y_=c.iloc[i-209:i+1].copy(); y_.iloc[-1]=p; x=y_.diff(); a1,b1=wild(x.clip(lower=0),2).iloc[-1],wild(-x.clip(upper=0),2).iloc[-1]; J.append(('night',bool(p>y_.iloc[-200:].mean() and 100*a1/(a1+b1)<10),s,'call',T1(D[i],15,55),D[i+1],D[i+1],float(d.c.iloc[76])))
go(J)
# orb
by={k:v for k,v in f.groupby(f.index.date) if len(v)==78}; K=sorted(by); rg=pd.Series({k:(v.h.iloc[:3].max()-v.l.iloc[:3].min())/v.o.iloc[0] for k,v in by.items()}); av=rg.shift().rolling(20).mean(); J=[]; tm=[]
for k in K[20:]:
    v=by[k]; hi,lo=v.h.iloc[:3].max(),v.l.iloc[:3].min()
    if not rg[k]<.8*av[k]: continue
    for j in range(3,30):
        if v.c.iloc[j]>hi or v.c.iloc[j]<lo: J.append(('orb',True,'SPY','call' if v.c.iloc[j]>hi else 'put',v.index[j]+pd.Timedelta(minutes=5),k,k,float(v.c.iloc[j]))); tm.append(j); break
for k in G.choice(K[20:],400): v=by[k]; j=int(G.choice(tm)); J.append(('orb',False,'SPY',str(G.choice(['call','put'])),v.index[j]+pd.Timedelta(minutes=5),k,k,float(v.c.iloc[j])))
go(J)
# cardwell
S0,TR=sigs(''); J=[]
def card(t0,s,flag):
    b=fi.searchsorted(min(t0+pd.Timedelta(minutes=60),t0.normalize()+pd.Timedelta(hours=16)))
    if b>=len(fi)-1 or b==0: return
    t1=fi[b]; J.append(('cardwell',flag,'SPY','call' if s>0 else 'put',t1,t1.date()+pd.Timedelta(days=7),t1.date()+pd.Timedelta(days=15),float(fc[b-1])))
for q in S0: card(q[0],q[1],True)
mix=[q[1] for q in S0]
for i in G.integers(110,len(y)-60,400): card(y.index[i],int(G.choice(mix)),False)
J=[j for j in J if j[5]+pd.Timedelta(days=8)<=end.date()]; go(J)
# stocks
J=[]
for s in SY:
    dl=yf.download(s,start='2023-06-01',auto_adjust=False,progress=False); dl.columns=[c[0] if isinstance(c,tuple) else c for c in dl.columns]; c=dl.Close.dropna(); D=[i.date() for i in c.index]; x=c.diff(); rs=100*wild(x.clip(lower=0),2)/wild(x.abs(),2); m=c.rolling(200).mean(); raw=day(s,start.date(),end.date())
    for i in range(210,len(D)-8):
        if D[i] not in raw.index: continue
        g=bool(c.iloc[i]>m.iloc[i] and rs.iloc[i]<10)
        if g or i%10==0: J.append(('stocks',g,s,'call',T1(D[i],15,55),D[i+1],D[i]+pd.Timedelta(days=9),float(raw[D[i]])))
go(J)
# ema
UN="""AAPL MSFT NVDA AMZN META GOOGL TSLA AVGO AMD NFLX ADBE CRM ORCL CSCO INTC QCOM TXN MU AMAT LRCX KLAC ADI INTU NOW PANW SNOW DDOG CRWD ZS NET MDB TEAM WDAY SHOP PYPL COIN HOOD SOFI ABNB UBER LYFT DASH RBLX U PLTR SNAP PINS SPOT ROKU TTD APP ANET DELL SMCI WDC STX HPQ IBM ACN INFY JPM BAC WFC GS MS C SCHW BLK AXP V MA COF USB PNC TFC UNH JNJ LLY PFE MRK ABBV TMO ABT DHR BMY AMGN GILD CVS CI VRTX REGN MRNA ISRG XOM CVX COP SLB EOG PSX MPC VLO OXY HAL DVN FANG WMT COST HD LOW TGT NKE SBUX MCD CMG PEP KO PG DIS BKNG MAR BA CAT DE GE HON UNP UPS FDX LMT RTX NOC MMM EMR ETN PH T VZ TMUS CMCSA LIN APD SHW FCX NEM NUE SPY QQQ IWM DIA SMH XLF XLE XLK XLV ARKK MSTR MARA RIOT CLSK HUT""".split(); J=[]
for s in UN:
    try:
        dl=yf.download(s,start='2021-01-01',auto_adjust=False,progress=False); dl.columns=[c[0] if isinstance(c,tuple) else c for c in dl.columns]; w=dl.Close.dropna().resample('W-FRI').last().dropna(); a,b=w.ewm(span=8,adjust=False).mean(),w.ewm(span=48,adjust=False).mean(); up=(a>b)&(a.shift()<=b.shift())
        for i in range(60,len(w)):
            if w.index[i]>=start.tz_localize(None) and w.index[i]<=end.tz_localize(None)-pd.Timedelta(days=20) and (up.iloc[i] or G.random()<.05): J.append((s,w.index[i],bool(up.iloc[i])))
    except Exception as z: print(s,z)
def em(z):
    s,t,sg=z
    try:
        px=day(s,(t+pd.Timedelta(days=1)).date(),(t+pd.Timedelta(days=5)).date())
        if px.empty: return None
        D=px.index[0]; S1=float(px.iloc[0]); ks=ref(s,'call',D,D+pd.Timedelta(days=85),D+pd.Timedelta(days=160),S1,.08); ks.sort(key=lambda k:(abs((pd.Timestamp(k['expiration_date']).date()-D).days-120)//15,abs(k['strike_price']-S1)))
        for k in ks[:5]:
            E=pd.Timestamp(k['expiration_date']).date()-pd.Timedelta(days=20); p=day(k['ticker'],D,min(E,end.date()))
            if len(p)>5 and p.index[0]==D: r=path('ema',sg,pd.Timestamp(D,tz=NY),float(p.iloc[0]),p.values[1:],np.array([(x-D).days for x in p.index[1:]],float),[pd.Timestamp(x) for x in p.index[1:]],.03,.03); r['open']=E>end.date(); return r
    except Exception as z: print(s,t,type(z).__name__,z)
with ThreadPoolExecutor(12) as ex: R=[r for r in ex.map(em,J) if r]
print('ema',len(J),len(R),flush=True); OUT.extend(R)
A=pd.DataFrame(OUT); A.to_pickle('research/classics/paths.pkl') if False else None
P=lambda x:'-' if x!=x else f'{100*x:.0f}%'; new=A.d>=pd.Timestamp('2026-01-01',tz=NY); XS=[f'x{a}_{b}' for a in(.25,.5,1,2,'none') for b in(0,.5)]
def ci(d,k):
    g=d.groupby(d.d.dt.date)[k].agg(['sum','count']).values; o=[]
    for _ in range(3000): q=g[G.integers(0,len(g),len(g))]; o.append(q[:,0].sum()/q[:,1].sum())
    return np.percentile(o,[2.5,97.5])
UNT={'night':'hours after 15:55 (trading)','orb':'hours','cardwell':'trading hours (6.5 = a session)','stocks':'trading hours (6.5 = a session)','ema':'calendar days'}
M=['# Highest and lowest value, and when','','Gains in % of the price paid, after costs, real contracts.']
for nm in('night','orb','cardwell','stocks','ema'):
    M+=['',f'## {nm} (time in {UNT[nm]})','','| Entries | Trades | Avg cost $ | Median top | Avg top | Median time of top | Median low | Median time of low | Low before top | Median worst before top | +25% | +50% | +100% | +200% | Time to +50% | Time to +100% | End, avg | End, win |','|'+'---|'*18]
    for sg,l in((True,'signal'),(False,'random')):
        d=A[(A.k==nm)&(A.sig==sg)]
        if len(d)<5: M.append(f'| {l} | {len(d)} |'); continue
        M.append(f"| {l} | {len(d)} | {d.cost.mean():.0f} | {P(d.top.median())} | {P(d.top.mean())} | {d.top_t.median():.1f} | {P(d.low.median())} | {d.low_t.median():.1f} | {P(d.low1.mean())} | {P(d.pre.median())} | {P(d['h0.25'].mean())} | {P(d['h0.5'].mean())} | {P(d.h1.mean())} | {P(d.h2.mean())} | {d['t0.5'].median():.1f} | {d.t1.median():.1f} | {P(d.end.mean())} | {P((d.end>0).mean())} |")
    d=A[(A.k==nm)&A.sig]; r=A[(A.k==nm)&~A.sig]
    if nm=='ema': bins=[0,14,30,45,60,75,200]; tc,lc=d.top_t,d.low_t
    elif nm in('night','orb'): bins=[9.5,10,11,12,13,14,15,16.1]; h=lambda x:x.map(lambda q:q.hour+q.minute/60); tc,lc=h(d.top_c),h(d.low_c)
    else: bins=[0,6.5,13,19.5,26,32.5,39,200]; tc,lc=d.top_t,d.low_t
    M+=['','| When | '+' | '.join(f'{a}-{b}' for a,b in zip(bins,bins[1:]))+' |','|'+'---|'*len(bins)]+[f"| {l} | "+' | '.join(P(((x>=a)&(x<b)).mean()) for a,b in zip(bins,bins[1:]))+' |' for l,x in(('top',tc),('low',lc))]
    o=d[d.d<pd.Timestamp('2026-01-01',tz=NY)]; w=d[d.d>=pd.Timestamp('2026-01-01',tz=NY)]; best=max(XS,key=lambda k:o[k].mean())
    M+=['','| Exit (target_stop) | Win | Avg | 95% range | 2025 | 2026 | Random avg |','|'+'---|'*7]
    for k in XS: lo,hi=ci(d,k); M.append(f"| {k[1:]}{' **chosen on 2025**' if k==best else ''} | {P((d[k]>0).mean())} | {P(d[k].mean())} | {P(lo)}..{P(hi)} | {P(o[k].mean())} | {P(w[k].mean())} | {P(r[k].mean())} |")
open('research/classics/paths.md','w').write('\n'.join(M)); print('\n'.join(M))
