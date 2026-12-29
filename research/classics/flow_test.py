"""Flow scanner (intraday signals since 2026-10-21) on its own contracts with real prices: highest value, lowest value, when. Fixed before the run
(2026-12-30). Bought at the first 5-minute bar after the alert, followed (a) to 15:50 the same day and (b) to expiry. Random: the same stocks, sides and
days to expiry at the same clock times on other days of the period, nearest strike. Costs 1.5% (at least $0.03) a side plus commission."""
import json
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

H=json.load(open('research/classics/flow_signals.json')); t0=min(h[3] for h in H)[:10]; DAYS=[x for x in sorted(set(f.index.date)) if str(x)>=t0]; IX={x:i for i,x in enumerate(DAYS)}
def one(z):
    g,tk,dr,when,con,sc=z
    try:
        t1=pd.Timestamp(when).tz_convert(NY).ceil('5min'); D=t1.date(); cp='C' if dr=='bull' else 'P'
        if g=='random':
            spot=bars(tk,D,D); spot=float(spot[spot.index<t1].c.iloc[-1]); ks=ref(tk,'call' if cp=='C' else 'put',D,D+pd.Timedelta(days=con),D+pd.Timedelta(days=con+6),spot,.05)
            if not ks: return []
            E=min(k['expiration_date'] for k in ks); tic=min((k for k in ks if k['expiration_date']==E),key=lambda k:abs(k['strike_price']-spot))['ticker']; E=pd.Timestamp(E).date()
        else:
            a,b=con.split(' '); E=pd.to_datetime(b,format='%d/%m/%Y').date(); tic=f"O:{tk.replace('.','')}{E:%y%m%d}{a[-1]}{int(round(float(a[:-1])*1000)):08d}"
        q=bars(tic,D,min(E,end.date()))
        if q.empty: return []
        q=q.between_time('09:30','15:49'); a=q[(q.index>=t1)&(q.index<=t1+pd.Timedelta(minutes=15))]
        if a.empty: return []
        w=q[q.index>=a.index[0]+pd.Timedelta(minutes=5)]; o=[]
        for nm,v in(('same day',w[w.index.date==D]),('to expiry',w if E<=end.date() else w[:0])):
            if len(v):
                t=np.array([(IX[x.date()]-IX[D])*6.5 for x in v.index])+v.index.hour+v.index.minute/60-t1.hour-t1.minute/60; r=path(nm,g,t1,float(a.o.iloc[0]),v.c.values.astype(float),t,list(v.index)); r.update(score=sc,dte=(E-D).days,tk=tk); o.append(r)
        return o
    except Exception as e: print(g,tk,when,type(e).__name__,e); return []
J=[(h[0],h[1],h[2],h[3],h[4],h[5]) for h in H]; HH=[h for h in H if h[0]=='history']
for n in range(500):
    h=HH[int(G.integers(len(HH)))]; t=pd.Timestamp(h[3]).tz_convert(NY); d=DAYS[int(G.integers(len(DAYS)-1))]; dte=(pd.to_datetime(h[4].split(' ')[1],format='%d/%m/%Y').date()-t.date()).days; J.append(('random',h[1],h[2],T1(d,t.hour,t.minute).isoformat(),dte,0))
with ThreadPoolExecutor(12) as ex: R=[r for x in ex.map(one,J) for r in x]
A=pd.DataFrame(R); P=lambda x:'-' if x!=x else f'{100*x:.0f}%'; XS=[f'x{a}_{b}' for a in(.25,.5,1,2,'none') for b in(0,.5)]
def ci(d,k):
    g=d.groupby(d.d.dt.date)[k].agg(['sum','count']).values; o=[]
    for _ in range(3000): q=g[G.integers(0,len(g),len(g))]; o.append(q[:,0].sum()/q[:,1].sum())
    return np.percentile(o,[2.5,97.5])
M=['# Flow scanner on its own contracts','',f'Signals {len(HH)}, blocked {len(H)-len(HH)}.']
hr=lambda x:x.map(lambda q:q.hour+q.minute/60)
for nm in('same day','to expiry'):
    M+=['',f'## {nm} (hours of trading after entry; 6.5 = a session)','','| Entries | Trades | Cost $ | Median top | at hour | clock NY | Median low | at hour | clock NY | Low first | Worst before top | +25% | +50% | +100% | +200% | to +50% | to +100% | End avg | End win |','|'+'---|'*19]
    B=A[A.k==nm]
    for l,d in(('signals',B[B.sig=='history']),('score 80+',B[(B.sig=='history')&(B.score>=80)]),('score under 80',B[(B.sig=='history')&(B.score<80)]),('blocked',B[B.sig=='blocked']),('random',B[B.sig=='random'])):
        if len(d)<8: M.append(f'| {l} | {len(d)} |'); continue
        M.append(f"| {l} | {len(d)} | {d.cost.mean():.0f} | {P(d.top.median())} | {d.top_t.median():.1f} | {hr(d.top_c).median():.1f} | {P(d.low.median())} | {d.low_t.median():.1f} | {hr(d.low_c).median():.1f} | {P(d.low1.mean())} | {P(d.pre.median())} | {P(d['h0.25'].mean())} | {P(d['h0.5'].mean())} | {P(d.h1.mean())} | {P(d.h2.mean())} | {d['t0.5'].median():.1f} | {d.t1.median():.1f} | {P(d.end.mean())} | {P((d.end>0).mean())} |")
    d=B[B.sig=='history'].sort_values('d'); r=B[B.sig=='random']; m=d.d.iloc[len(d)//2]; M+=['','| Exit | Win | Avg | 95% range | Half 1 | Half 2 | Random |','|'+'---|'*7]
    for k in XS: lo,hi=ci(d,k); M.append(f"| {k[1:]} | {P((d[k]>0).mean())} | {P(d[k].mean())} | {P(lo)}..{P(hi)} | {P(d[d.d<m][k].mean())} | {P(d[d.d>=m][k].mean())} | {P(r[k].mean())} |")
open('research/classics/flow.md','w').write('\n'.join(M)); print('\n'.join(M))
