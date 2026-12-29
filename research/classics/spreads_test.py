"""Two spread questions. Rules fixed before the run (2026-12-29).
A) 0DTE at 09:35: sell a 20-delta put spread, and the iron condor with a 20-delta call spread. Width $2 on SPY and QQQ (the post used $20 on SPX).
   20-delta strike = S*exp(-/+0.84*sd), sd = at-the-money straddle / (0.8*S). Take profit at 25/50/75% of the credit on 5-minute closes, or hold to
   15:55 and settle at intrinsic. Costs: $0.01 per leg per side plus $0.65 commission per leg per side; no exit cost when all legs expire worthless.
B) One-night dip (close above the 200-day average, RSI(2) < 10): the at-the-money call against a call debit spread (sell the strike 0.5% higher),
   and an at-the-money put credit spread 0.5% wide. Buy 15:55, sell next 09:35. Costs $0.02 per leg per side plus $0.65 per leg per side.
PASS: average > 0 with bootstrap 95% low > 0, and both halves positive."""
import math,datetime as dt
src=open('research/classics/discover.py').read(); exec(src[:src.index("print('jobs'")])
G=np.random.default_rng(11); M=['# Spread tests','',f'Real contract prices, SPY and QQQ. $ per one spread after costs.','','## A. Same-day selling at 09:35','','| Symbol | Trade | Exit | Days | Win | Avg credit $ | Avg $ | 95% low | 95% high | % of max loss | Avg win | Avg loss | Wins to repay a loss | Half 1 | Half 2 | Worst | Max DD | Avg $ without costs | Verdict |','|'+'---|'*19]
def stat(x):
    x=np.array(x); lo,hi=np.percentile(x[G.integers(0,len(x),(5000,len(x)))].mean(1),[2.5,97.5]); h=len(x)//2; cu=np.r_[0,x.cumsum()]; return x.mean(),lo,hi,x[:h].mean(),x[h:].mean(),x.min(),(np.maximum.accumulate(cu)-cu).max()
def leg(s,d,cp,k):
    if (s,d,cp,k) not in DB['z']: one(('z',s,d,d,cp,k))
    return DB['z'].get((s,d,cp,k))
def path(a): return pd.Series(a[2]).ffill().values
miss={}
for s in('SPY','QQQ'):
    u=DB['u'][s]; T=[]; ms=0
    days=[(d,q) for d,q in u.groupby(u.index.date) if len(q)==78]
    def day(z):
        d,q=z; S=float(q.o.iloc[1]); k=round(S); c,p=leg(s,d,'C',k),leg(s,d,'P',k); st=c[0,1]+p[0,1]
        if st!=st or st<=0: return None
        sd=st/(.8*S); kp,kc=round(S*math.exp(-.84*sd)),round(S*math.exp(.84*sd)); L=[leg(s,d,'P',kp),leg(s,d,'P',kp-2),leg(s,d,'C',kc),leg(s,d,'C',kc+2)]
        if any(a[0,1]!=a[0,1] for a in L): return None
        end=float(q.c.iloc[-1]); iv=[max(kp-end,0),max(kp-2-end,0),max(end-kc,0),max(end-kc-2,0)]; out={'d':d}
        for nm,ix in(('put spread',(0,1)),('iron condor',(0,1,2,3))):
            sg=[1,-1,1,-1]; cr=sum(sg[i]*L[i][0,1] for i in ix); n=len(ix); P=np.nansum([sg[i]*np.nan_to_num(path(L[i]),nan=L[i][0,1]) for i in ix],axis=0); fee=.0165*n
            for t in(.25,.5,.75,None):
                hit=np.nonzero(P[1:76]<=cr*(1-t))[0] if t else []
                if len(hit): g=cr-P[1+hit[0]]; net=g-2*fee
                else: v=sum(sg[i]*iv[i] for i in ix); g=cr-v; net=g-fee-(fee if v>0 else 0)
                out[nm,t]=(100*net,100*g,100*cr)
        return out
    with ThreadPoolExecutor(10) as ex: R=[r for r in ex.map(day,days)]
    miss[s]=(sum(r is None for r in R),len(R)); R=[r for r in R if r]
    for nm in('put spread','iron condor'):
        for t in(.25,.5,.75,None):
            z=np.array([r[nm,t] for r in R]); x=z[:,0]; a=stat(x); w,l=x[x>0].mean(),x[x<=0].mean(); ok=a[1]>0 and a[3]>0 and a[4]>0
            M.append(f"| {s} | {nm} | {'hold' if t is None else f'{t:.0%}'} | {len(x)} | {100*(x>0).mean():.0f}% | {z[:,2].mean():.0f} | {a[0]:.1f} | {a[1]:.1f} | {a[2]:.1f} | {100*np.mean(x/(200-z[:,2])):.1f} | {w:.0f} | {l:.0f} | {-l/w:.1f} | {a[3]:.1f} | {a[4]:.1f} | {a[5]:.0f} | {a[6]:.0f} | {z[:,1].mean():.1f} | {'PASS' if ok else 'FAIL'} |")
M+=['',f'Days without a price: {miss}','','## B. One-night dip: single call against spreads','','| Symbol | Days | Structure | Trades | Win | Avg cost/risk $ | Avg $ | 95% low | % of risk | Worst | Max DD | Half 1 | Half 2 | Verdict |','|'+'---|'*14]
for s in('SPY','QQQ'):
    u=DB['u'][s]; dl=yf.download(s,start='2023-06-01',auto_adjust=False,progress=False); dl.columns=[c[0] if isinstance(c,tuple) else c for c in dl.columns]; c=dl.Close; D=[i.date() for i in dl.index]; g={d:q for d,q in u.groupby(u.index.date)}; rows={'signal':[],'every day':[]}
    for i in range(200,len(D)-1):
        d=D[i]
        if d not in g or len(g[d])!=78 or D[i+1] not in g or len(g[D[i+1]])!=78: continue
        p=float(g[d].c.iloc[-2]); z=c.iloc[:i+1].copy(); z.iloc[-1]=float(g[d].c.iloc[75]); y=z.diff(); a1,b1=wild(y.clip(lower=0),2).iloc[-1],wild(-y.clip(upper=0),2).iloc[-1]; sig=z.iloc[-1]>z.iloc[-200:].mean() and 100*a1/(a1+b1)<10
        k0,k1,km=round(p),round(p*1.005),round(p*.995); A,O,P,W=[DB['n'].get((s,d,*q)) for q in(('C',k0),('C',k1),('P',k0),('P',km))]
        if any(a is None or a[0][0,77]!=a[0][0,77] for a in(A,O,P,W)): continue
        X=lambda a:next((a[1][0,t] for t in(1,2,3) if a[1][0,t]==a[1][0,t]),np.nan); e=[a[0][0,77] for a in(A,O,P,W)]; v=[X(a) for a in(A,O,P,W)]
        if any(b!=b for b in v): continue
        r={'one call':(100*(max(v[0]-.02,0)-e[0]-.02)-1.3,100*(e[0]+.02)),'call debit spread':(100*(v[0]-v[1]-e[0]+e[1]-.08)-2.6,100*(e[0]-e[1]+.04)),'put credit spread':(100*(e[2]-e[3]-v[2]+v[3]-.08)-2.6,100*(k0-km-e[2]+e[3]+.04))}
        rows['every day'].append(r)
        if sig: rows['signal'].append(r)
    for w,q in rows.items():
        for nm in('one call','call debit spread','put credit spread'):
            x=np.array([r[nm][0] for r in q]); k=np.array([r[nm][1] for r in q]); a=stat(x); ok=a[1]>0 and a[3]>0 and a[4]>0
            M.append(f"| {s} | {w} | {nm} | {len(x)} | {100*(x>0).mean():.0f}% | {k.mean():.0f} | {a[0]:.1f} | {a[1]:.1f} | {100*x.sum()/k.sum():.1f} | {a[5]:.0f} | {a[6]:.0f} | {a[3]:.1f} | {a[4]:.1f} | {('PASS' if ok else 'FAIL') if w=='signal' else ''} |")
open('research/classics/spreads.md','w').write('\n'.join(M)); print('\n'.join(M))
