"""Contract-first search on SPY 0DTE and overnight 1DTE options. Protocol fixed before the run (2026-12-29).
Search on the first 60% of days (SPY). Rank by t-stat of return on risk, at least 40 trades, average > 0, at most 2 variants per
signal, take the top 10. Judge them once on the last 40% (one-sided p < 0.05/10, average > 0) and on QQQ all days (average > 0).
Costs: $0.02 per leg per side plus $0.65 per leg per side. 5-minute bars, fills at the bar open after the signal bar."""
import os,re,time,pickle,sys,numpy as np,pandas as pd,requests,yfinance as yf
from concurrent.futures import ThreadPoolExecutor
src=open('research/classics/stocks_test.py').read(); exec(src[src.index('KEY='):src.index('def wild')]); wild=lambda x,n:x.ewm(alpha=1/n,adjust=False).mean()
CF='research/classics/chain.pkl'; T0=time.time(); BUD=float(os.environ.get('BUDGET_MIN','300'))*60
end=pd.Timestamp.now(NY).normalize()-pd.Timedelta(days=1); start=end-pd.DateOffset(years=2)+pd.Timedelta(days=3)
DB=pickle.load(open(CF,'rb')) if os.path.exists(CF) else {'u':{},'z':{},'n':{}}
def grid(b):
    a=np.full((3,78),np.nan,'f4')
    if len(b):
        s=((b.index.hour*60+b.index.minute-570)//5).values; m=(s>=0)&(s<78); a[0,s[m]]=b.o.values[m]; a[1,s[m]]=b.l.values[m]; a[2,s[m]]=b.c.values[m]
    return a
def one(j):
    kind,s,D,X,cp,k=j; key=(s,D,cp,k)
    if key in DB[kind] or time.time()-T0>BUD: return
    b=bars(f"O:{s}{X:%y%m%d}{cp}{int(k*1000):08d}",D,X)
    if kind=='z': DB['z'][key]=grid(b)
    else:
        dd=np.array([q.date() for q in b.index]) if len(b) else np.array([]); DB['n'][key]=(grid(b[dd==D]) if len(b) else grid(b),grid(b[dd==X]) if len(b) else grid(b))
jobs=[]
for s in('SPY','QQQ'):
    if s not in DB['u']:
        u=[];a=start
        while a<end: b=min(a+pd.Timedelta(days=60),end); u.append(bars(s,a.date(),b.date())); a=b+pd.Timedelta(days=1)
        u=pd.concat([z for z in u if len(z)]); DB['u'][s]=u[~u.index.duplicated()].between_time('09:30','15:59')
    u=DB['u'][s]; g=u.groupby(u.index.date); days=[d for d,q in g if len(q)==78]; al=[d for d,_ in g]
    for d,q in g:
        if len(q)!=78: continue
        for k in range(int(q.l.min()*.994),int(np.ceil(q.h.max()*1.006))+1):
            for cp in'CP': jobs.append(('z',s,d,d,cp,k))
        i=al.index(d)
        if i+1<len(al) and al[i+1] in days:
            p=q.c.iloc[-2]
            for k in{round(p),round(p*1.005),round(p*.995)}:
                for cp in'CP': jobs.append(('n',s,d,al[i+1],cp,k))
print('jobs',len(jobs),flush=True)
with ThreadPoolExecutor(12) as ex:
    for i,_ in enumerate(ex.map(one,jobs)):
        if i%5000==0: print(i,round(time.time()-T0),flush=True)
pickle.dump(DB,open(CF,'wb')); print('collected',round(time.time()-T0),flush=True)
slot=lambda t:(int(t[:2])*60+int(t[3:])-570)//5
C=.02; F=.0065
def val(a,t,intr):           # exit value at slot t
    if a[0,t]==a[0,t]: return a[0,t]
    w=a[2,:t]; w=w[~np.isnan(w)]; return w[-1] if len(w) else intr
def build(s):
    u=DB['u'][s]; dl=yf.download(s,start='2023-06-01',auto_adjust=False,progress=False); dl.columns=[c[0] if isinstance(c,tuple) else c for c in dl.columns]
    vx=yf.download('^VIX',start='2023-06-01',progress=False); vx=vx.Close.squeeze(); vx.index=vx.index.date
    c=dl.Close; x=c.diff(); up,dn=wild(x.clip(lower=0),2),wild(-x.clip(upper=0),2); rsi=100*up/(up+dn); ma=c.rolling(200).mean(); D=[i.date() for i in dl.index]; pos={d:i for i,d in enumerate(D)}
    out=[]; hist=[]
    G=u.groupby(u.index.date); days=[d for d,_ in G]
    for di,(d,q) in enumerate(G):
        if len(q)!=78 or d not in pos: continue
        i=pos[d]; o,h,l,cl,v=[q[k].values for k in'ohlcv']; pc,pr=c.iloc[i-1],rsi.iloc[i-1]; bull=c.iloc[i-1]>ma.iloc[i-1]; pv=vx.get(D[i-1],np.nan); pday=np.sign(c.iloc[i-1]-c.iloc[i-2])
        r15=(h[:3].max()-l[:3].min())/o[0]; nar=len(hist)>=20 and r15<.8*np.mean(hist[-20:]); hist.append(r15); vw=np.cumsum((h+l+cl)/3*v)/np.cumsum(v)
        def sigs(t):
            p=cl[t-1]; m=np.sign(p-o[0]); mv=p/o[0]-1; g=np.sign(o[0]/pc-1); gm=o[0]/pc-1; w=np.sign(p-vw[t-1]); b=np.sign(p-pc); l6=np.sign(p-cl[max(0,t-7)]) if t>=7 else 0
            hi,lo=h[:t].max(),l[:t].min(); loc=(p-lo)/max(hi-lo,1e-9)
            S={'always up':1,'always down':-1,'follow day move':m,'fade day move':-m,'follow vs prev close':b,'fade vs prev close':-b,'day+prev close agree':m if m==b else 0,'fade when they agree':-m if m==b else 0,'follow VWAP side':w,'fade VWAP side':-w,
            'follow last 30m':l6,'fade last 30m':-l6,'follow gap':g if abs(gm)>.003 else 0,'fade gap':-g if abs(gm)>.003 else 0,'follow move>0.4%':m*(abs(mv)>.004),'fade move>0.4%':-m*(abs(mv)>.004),'follow move>0.8%':m*(abs(mv)>.008),'fade move>0.8%':-m*(abs(mv)>.008),
            'narrow open, follow':m*nar,'narrow open, fade':-m*nar,'RSI2<10 bull, up':1*(bull and pr<10),'RSI2>90, down':-1*(pr>90),'after down day, up':1*(pday<0),'after up day, up':1*(pday>0),'VIX>20 follow':m*(pv>20),'VIX>20 fade':-m*(pv>20),'VIX<16 follow':m*(pv<16),'VIX<16 fade':-m*(pv<16),
            'near day high, follow':(1 if loc>.9 else -1 if loc<.1 else 0),'near day extreme, fade':(-1 if loc>.9 else 1 if loc<.1 else 0),'Monday up':1*(d.weekday()==0),'Friday up':1*(d.weekday()==4),'Friday follow':m*(d.weekday()==4)}
            return S
        def trade(get,sd,k0,k1,km,t,xs,intr,cont):      # returns {(structure,exit):(pnl per share, risk)}
            cp,op='CP' if sd>0 else 'PC'; A=get(cp,k0);O=get(cp,k1 if sd>0 else km);SP=get(op,k0);LP=get(op,km if sd>0 else k1); R={}
            e=lambda a:a[0][0,t] if a is not None else np.nan
            for nm,x in xs:
                V=lambda a,cc,k:val(a[1],x,intr(cc,k,x)); a,b,p,w=e(A),e(O),e(SP),e(LP); kO=k1 if sd>0 else km; kL=km if sd>0 else k1
                if a>.05: y=a+C; R['ATM',nm]=(max(V(A,cp,k0)-C,0)-y-2*F,y)
                if b>.05: y=b+C; R['OTM',nm]=(max(V(O,cp,kO)-C,0)-y-2*F,y)
                if a>.05 and b==b and a-b>.05: y=a-b+2*C; R['debit spread',nm]=(V(A,cp,k0)-V(O,cp,kO)-2*C-y-4*F,y)
                if p>.05 and w==w and p-w>.05: cr=p-w-2*C; rk=abs(k0-kL)-cr; R['credit spread',nm]=(cr-(V(SP,op,k0)-V(LP,op,kL))-2*C-4*F,max(rk,.2))
            if cont and e(A)>.05:                       # 35% stop, same day only
                y=e(A)+C; st=.65*y; g=A[1]; x=xs[-1][1]; px=None
                for j in range(t,x):
                    if g[1,j]<=st: px=min(st,g[0,j] if j>t else st); break
                R['ATM stop 35%',xs[-1][0]]=(max((px if px is not None else val(g,x,intr(cp,k0,x)))-C,0)-y-2*F,y)
            return R
        for tn in('09:35','09:45','10:00','10:30','11:30','12:30','13:30','14:30','15:15'):
            t=slot(tn); p=o[t]; k0,k1,km=round(p),round(p*1.005),round(p*.995); S=sigs(t); intr=lambda cp,k,x:max((o[x]-k)*(1 if cp=='C' else -1),0); memo={}
            def get(cp,k):
                a=DB['z'].get((s,d,cp,k)); return None if a is None else (a,a)
            xs=[(f'+{n}m',t+n//5) for n in(30,60,120) if t+n//5<slot('15:50')]+[('15:50',slot('15:50'))]
            for sd in(1,-1): memo[sd]=trade(get,sd,k0,k1,km,t,xs,intr,True)
            for nm,sd in S.items():
                if sd: out+=[(d,nm,tn,st,ex,a,b) for (st,ex),(a,b) in memo[int(sd)].items()]
        if di+1<len(days):
            X=days[di+1]; q2=G.get_group(X)
            if len(q2)==78:
                t=slot('15:55'); p=cl[-2]; k0,k1,km=round(p),round(p*1.005),round(p*.995); o2=q2.o.values; S=sigs(t); z=c.iloc[:i+1].copy(); z.iloc[-1]=p; y=z.diff(); a1,b1=wild(y.clip(lower=0),2).iloc[-1],wild(-y.clip(upper=0),2).iloc[-1]; rr=100*a1/(a1+b1); S['RSI2<10 bull, up']=1*(p>z.iloc[-200:].mean() and rr<10); S['RSI2>90, down']=-1*(rr>90)
                intr=lambda cp,k,x:max((o2[x]-k)*(1 if cp=='C' else -1),0); get=lambda cp,k:DB['n'].get((s,d,cp,k)); xs=[('next '+w,slot(w)) for w in('09:35','10:00','12:00','15:50')]
                memo={sd:trade(get,sd,k0,k1,km,t,xs,intr,False) for sd in(1,-1)}
                for nm,sd in S.items():
                    if sd: out+=[(d,nm,'15:55',st,ex,a,b) for (st,ex),(a,b) in memo[int(sd)].items()]
    f=pd.DataFrame(out,columns=['d','sig','ent','st','ex','pnl','risk']); f['r']=f.pnl/f.risk; print(s,len(f),f.d.nunique(),flush=True); return f
sp,qq=build('SPY'),build('QQQ'); dd=sorted(sp.d.unique()); cut=dd[int(.6*len(dd))]; K=['sig','ent','st','ex']
def ag(f): z=f.groupby(K).agg(n=('r','size'),m=('r','mean'),sd=('r','std'),win=('pnl',lambda x:(x>0).mean()),usd=('pnl',lambda x:100*x.mean())); z['t']=z.m/z.sd*z.n**.5; return z
A,H,Q=ag(sp[sp.d<cut]),ag(sp[sp.d>=cut]),ag(qq); E=A[(A.n>=40)]; P=E[E.m>0].sort_values('t',ascending=False); pick=[];cnt={}
for k in P.index:
    if cnt.get(k[0],0)<2: pick.append(k); cnt[k[0]]=cnt.get(k[0],0)+1
    if len(pick)==10: break
from math import erfc
M=['# Contract-first search','',f'SPY {dd[0]} to {dd[-1]}, {len(dd)} days; search before {cut}. Combinations with 40+ trades: {len(E)}; positive in search: {(E.m>0).sum()} ({100*(E.m>0).mean():.0f}%); t>2: {(E.t>2).sum()}.','','Structure averages in search / holdout (all signals pooled, % of risk): '+'; '.join(f"{s}: {100*sp[(sp.st==s)&(sp.d<cut)].r.mean():.1f} / {100*sp[(sp.st==s)&(sp.d>=cut)].r.mean():.1f}" for s in sorted(sp.st.unique())),'']
W=P.head(200).index; h=H.reindex(W).m.dropna(); M+=[f'Of the best 200 in search, {(h>0).mean()*100:.0f}% stayed positive in the holdout; average {100*P.head(200).m.mean():.1f}% became {100*h.mean():.1f}%.','','| Signal | Entry | Structure | Exit | Search n | win | % of risk | $ | t | Holdout n | win | % of risk | $ | p | QQQ n | % | $ | Verdict |','|'+'---|'*18]
def line(k,v=True):
    a=A.loc[k]; z=H.loc[k] if k in H.index else None; q=Q.loc[k] if k in Q.index else None
    if z is None or q is None: return
    p=.5*erfc(z.t/2**.5); ok=p<.005 and z.m>0 and q.m>0; M.append(f"| {k[0]} | {k[1]} | {k[2]} | {k[3]} | {a.n:.0f} | {100*a.win:.0f}% | {100*a.m:.1f} | {a.usd:.0f} | {a.t:.2f} | {z.n:.0f} | {100*z.win:.0f}% | {100*z.m:.1f} | {z.usd:.0f} | {p:.3f} | {q.n:.0f} | {100*q.m:.1f} | {q.usd:.0f} | {('PASS' if ok else 'FAIL') if v else ''} |")
for k in pick: line(k)
M+=['','## Robust in all three (exploratory, not a proof): t>1.5 search, t>1 holdout, t>1 QQQ','','| Signal | Entry | Structure | Exit | Search n | win | % of risk | $ | t | Holdout n | win | % of risk | $ | p | QQQ n | % | $ | |','|'+'---|'*18]
J=E.join(H,rsuffix='h').join(Q,rsuffix='q'); J=J[(J.t>1.5)&(J.th>1)&(J.tq>1)]; J['s']=J.t+J.th+J.tq
for k in J.sort_values('s',ascending=False).index[:25]: line(k,False)
M.append(f'\nCount: {len(J)}.'); open('research/classics/discover.md','w').write('\n'.join(M)); print('\n'.join(M))
sp.to_pickle('research/classics/sp.pkl'); qq.to_pickle('research/classics/qq.pkl')
