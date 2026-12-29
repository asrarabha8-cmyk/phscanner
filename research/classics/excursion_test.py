"""How far each trade went for and against us, and which target/stop that supports. Rules fixed before the run (2026-12-29).
Spreads: same entries as duration_test.py, valued on 30-minute closes of both/all legs. Peak and trough are gains as % of the credit.
Exit grid: target 25/50/75/90% of credit or none; stop at a loss of 1x/2x/3x credit or none. The best pair is picked on the first half of the
entries (SPY and QQQ together) and judged once on the second half. Fills at the 30-minute close where the level is seen, plus costs.
Dip: the one-night call, valued on 5-minute closes from 09:35 to 15:50 the next session. Grid: target +25/50/100/200% or none, stop -30/-50/-70% or
none, first check at 09:35, otherwise sell at 09:35, 10:00, 12:00 or 15:50; same half-and-half selection. Comparison: sell everything at 09:35.
The peak itself can only be known afterwards, so it is a ceiling, not a result."""
import math,itertools,pickle
from concurrent.futures import ThreadPoolExecutor
src=open('research/classics/duration_test.py').read(); src=src[src.index('import math'):src.index("    P=[x.reindex(D)")]
src=src.replace("[day(ks['put'][ps],d,E),day(ks['put'][pl],d,E),day(ks['call'][cs],d,E),day(ks['call'][cl],d,E)]","[intra(k,d,E) for k in(ks['put'][ps],ks['put'][pl],ks['call'][cs],ks['call'][cl])]").replace("x.empty or x.index[0]!=d for x in L","x.empty or x.index[0].date()!=d for x in L")
def intra(t,a,b):
    r=api(f'{B}/v2/aggs/ticker/{t}/range/30/minute/{a}/{b}',adjusted='false',sort='asc',limit=50000).get('results') or []
    s=pd.Series({pd.Timestamp(x['t'],unit='ms',tz='UTC').tz_convert(NY):x['c'] for x in r},dtype=float); return s.between_time('09:30','15:59') if len(s) else s
src+='''    J=pd.concat(L,axis=1).sort_index().ffill(); J=J[J.index>=pd.Timestamp(d,tz=NY)+pd.Timedelta(hours=15,minutes=30)].dropna()
    if len(J)<5 or J.index[0].date()!=d: return None
    F=px[D[-1]]; iv=[max(ps-F,0),max(pl-F,0),max(F-cs,0),max(F-cl,0)]; sg=[1,-1,1,-1]; out=dict(d=d,s=s,dte=dte)
    for nm,ix,w in(('put spread',(0,1),ps-pl),('iron condor',(0,1,2,3),max(ps-pl,cl-cs))):
        V=sum(sg[i]*J.iloc[:,i].values for i in ix); cr=V[0]; v=sum(sg[i]*iv[i] for i in ix)
        if cr<=.1 or w-cr<=.2: return None
        ses=np.array([x.date() for x in J.index]); u={q:i for i,q in enumerate(sorted(set(ses)))}
        out[nm]=dict(cr=cr,g=np.clip(cr-V[1:],-(w-cr),cr),v=v,legs=len(ix),ses=np.array([u[q] for q in ses])[1:],risk=w-cr)
    return out
'''
exec(src)
def pnl(r,t,s):
    fee=.0265*r['legs'];cr=r['cr'];g=r['g']; a=np.full(len(g),False)
    if t: a|=g>=t*cr
    if s: a|=g<=-s*cr
    k=np.nonzero(a)[0]
    if len(k): return 100*(g[k[0]]-2*fee),r['ses'][k[0]]
    return 100*(cr-r['v']-fee-(fee if r['v']>0 else 0)),r['ses'][-1]
def ci(x,b=8):
    x=np.array(x); n=len(x); b=min(b,n//3); z=[np.concatenate([x[i:i+b] for i in G.integers(0,n-b+1,n//b+1)])[:n].mean() for _ in range(4000)]; return np.percentile(z,[2.5,97.5])
M=['# Peak and trough of each trade, and the exits they support','','## Spreads','','| Days | Trade | Trades | Median peak % of credit | Median session of the peak | Median trough % | Losers that were first up 25% | up 50% | Winners that were first down 1x credit | down 2x |','|'+'---|'*10]; A=[]
for s in('SPY','QQQ'):
    px=day(s,start.date(),end.date()); ix=pd.DatetimeIndex(px.index); wk=pd.Series(px.index,index=ix).groupby(ix.to_period('W')).first().tolist()
    for dte in(7,14,30,45):
        with ThreadPoolExecutor(10) as ex: A+=[r for r in ex.map(one,[(s,d,dte,px) for d in wk]) if r]
N=['','| Days | Trade | Exit picked on first half | First half avg $ | Second half trades | Win | Avg $ | 95% low | 95% high | Avg win | Avg loss | Worst | Max DD | Sessions held | Hold to the end, second half | Verdict |','|'+'---|'*16]; X=['','Every exit for the 14-day put spread (all entries):','','| Target | Stop | Win | Avg $ | Half 1 | Half 2 | Worst |','|'+'---|'*7]
pc=lambda a:f'{100*np.mean(a):.0f}%' if len(a) else '-'
for dte in(7,14,30,45):
    for nm in('put spread','iron condor'):
        R=[(r['d'],r[nm]) for r in sorted(A,key=lambda r:(r['d'],r['s'])) if r['dte']==dte]
        if len(R)<40: continue
        Z=[r for _,r in R]; pk=np.array([z['g'].max()/z['cr'] for z in Z]); tr=np.array([z['g'].min()/z['cr'] for z in Z]); ps_=[z['ses'][z['g'].argmax()] for z in Z]; e=np.array([pnl(z,None,None)[0] for z in Z])
        M.append(f"| {dte} | {nm} | {len(Z)} | {100*np.median(pk):.0f} | {np.median(ps_):.0f} | {100*np.median(tr):.0f} | {pc(pk[e<=0]>=.25)} | {pc(pk[e<=0]>=.5)} | {pc(tr[e>0]<=-1)} | {pc(tr[e>0]<=-2)} |")
        mid=R[len(R)//2][0]; f=[z for d,z in R if d<mid]; q=[z for d,z in R if d>=mid]; grid=list(itertools.product((.25,.5,.75,.9,None),(1,2,3,None))); best=max(grid,key=lambda k:np.mean([pnl(z,*k)[0] for z in f]))
        p=np.array([pnl(z,*best) for z in q]); x=p[:,0]; lo,hi=ci(x); w,l=x[x>0],x[x<=0]; cu=np.r_[0,x.cumsum()]
        N.append(f"| {dte} | {nm} | target {best[0] or 'none'}, stop {best[1] or 'none'} | {np.mean([pnl(z,*best)[0] for z in f]):.1f} | {len(x)} | {pc(x>0)} | {x.mean():.1f} | {lo:.1f} | {hi:.1f} | {w.mean() if len(w) else 0:.0f} | {l.mean() if len(l) else 0:.0f} | {x.min():.0f} | {(np.maximum.accumulate(cu)-cu).max():.0f} | {p[:,1].mean():.0f} | {np.mean([pnl(z,None,None)[0] for z in q]):.1f} | {'PASS' if lo>0 else 'FAIL'} |")
        if dte==14 and nm=='put spread':
            for k in grid:
                y=np.array([pnl(z,*k)[0] for z in Z]); X.append(f"| {k[0] or 'none'} | {k[1] or 'none'} | {pc(y>0)} | {y.mean():.1f} | {np.mean([pnl(z,*k)[0] for z in f]):.1f} | {np.mean([pnl(z,*k)[0] for z in q]):.1f} | {y.min():.0f} |")
M+=N+X
# --- one-night dip
DB=pickle.load(open('research/classics/chain.pkl','rb')); wild=lambda x,n:x.ewm(alpha=1/n,adjust=False).mean(); T={'signal':[],'every day':[]}
for s in('SPY','QQQ'):
    dl=yf.download(s,start='2023-06-01',auto_adjust=False,progress=False); dl.columns=[c[0] if isinstance(c,tuple) else c for c in dl.columns]; c=dl.Close; D=[i.date() for i in dl.index]; u=DB['u'][s]; g={d:q for d,q in u.groupby(u.index.date)}
    for i in range(200,len(D)-1):
        d=D[i]
        if d not in g or len(g[d])!=78 or D[i+1] not in g or len(g[D[i+1]])!=78: continue
        a=DB['n'].get((s,d,'C',round(float(g[d].c.iloc[-2]))))
        if a is None or a[0][0,77]!=a[0][0,77]: continue
        z=c.iloc[:i+1].copy(); z.iloc[-1]=float(g[d].c.iloc[75]); y=z.diff(); a1,b1=wild(y.clip(lower=0),2).iloc[-1],wild(-y.clip(upper=0),2).iloc[-1]; o=a[1][0]; p=pd.Series(np.where(np.isnan(o),a[1][2],o)).ffill().values
        if p[1]!=p[1]: continue
        r=dict(d=d,s=s,e=float(a[0][0,77])+.02,p=p[1:77]); T['every day'].append(r)
        if z.iloc[-1]>z.iloc[-200:].mean() and 100*a1/(a1+b1)<10: T['signal'].append(r)
def dip(r,t,s,x):
    n={'09:35':0,'10:00':5,'12:00':29,'15:50':75}[x]; g=(r['p']-.02)/r['e']-1; h=np.full(n+1,False)
    if t: h|=g[:n+1]>=t
    if s: h|=g[:n+1]<=-s
    k=np.nonzero(h)[0]; k=k[0] if len(k) else n; return 100*max(g[k],-1)*r['e']-1.3
clock=lambda k:f'{(575+5*int(k))//60}:{(575+5*int(k))%60:02d}'
M+=['','## One-night dip, the call during the next session','','| Days | Trades | Median gain at 09:35 | Median peak | Avg peak | Median time of peak | Peak in first 30 min | Median trough | Peak >=50% | Peak >=100% | Losers at 09:35 that later reached +25% | Winners at 09:35 that later fell to -50% |','|'+'---|'*12]
for w,R in T.items():
    g=[(r['p']-.02)/r['e']-1 for r in R]; pk=np.array([x.max() for x in g]); tr=np.array([x.min() for x in g]); k=np.array([x.argmax() for x in g]); o=np.array([x[0] for x in g])
    M.append(f"| {w} | {len(R)} | {100*np.median(o):.0f}% | {100*np.median(pk):.0f}% | {100*pk.mean():.0f}% | {clock(np.median(k))} | {pc(k<=5)} | {100*np.median(tr):.0f}% | {pc(pk>=.5)} | {pc(pk>=1)} | {pc(pk[o<=0]>=.25)} | {pc(tr[o>0]<=-.5)} |")
R=sorted(T['signal'],key=lambda r:(r['d'],r['s'])); mid=R[len(R)//2]['d']; f=[r for r in R if r['d']<mid]; q=[r for r in R if r['d']>=mid]; grid=list(itertools.product((.25,.5,1,2,None),(.3,.5,.7,None),('09:35','10:00','12:00','15:50'))); sc=sorted(grid,key=lambda k:-np.mean([dip(r,*k) for r in f]))
M+=['','| Exit (target, stop, latest time) | First half avg $ | Second half trades | Win | Avg $ | 95% low | Worst | Whole period avg $ |','|'+'---|'*8]
for k in[sc[0],sc[1],sc[2],(None,None,'09:35'),(None,None,'10:00'),(None,None,'12:00'),(None,None,'15:50'),(.5,None,'15:50'),(1,.5,'15:50')]:
    x=np.array([dip(r,*k) for r in q]); M.append(f"| {k} | {np.mean([dip(r,*k) for r in f]):.1f} | {len(x)} | {pc(x>0)} | {x.mean():.1f} | {ci(x,3)[0]:.1f} | {x.min():.0f} | {np.mean([dip(r,*k) for r in R]):.1f} |")
open('research/classics/excursion.md','w').write('\n'.join(M)); print('\n'.join(M))
