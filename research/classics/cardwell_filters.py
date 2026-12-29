"""Cardwell Range Analyze [MarkitTick], published defaults: RSI 14, SMA 50, bull 40-80, bear 20-60, 2 confirm bars, no chop filter,
no higher timeframe, ATR 14, stop 1.5 ATR, targets 1/2/3 ATR. Rules fixed before the run (2026-12-29).
This version switches on the script's own filters: 4-hour regime (last completed bar) and ADX(14) >= 20.
Signal at a bar's close, entry at that close (as drawn). Price path checked on 5-minute bars; stop first when both are touched.
Every signal is one trade per target; not resolved after 200 bars = closed at market. Cost 0.02% per side.
Comparison: random bars, same side mix, same stop and targets."""
import re
src=open('research/classics/stocks_test.py').read(); exec(src[:src.index('ST=[]')].replace("adjusted='false'","adjusted='true'").replace('import os,math','import os,math')); G=np.random.default_rng(8)
end=pd.Timestamp.now(NY).normalize()-pd.Timedelta(days=1); start=end-pd.DateOffset(years=2)+pd.Timedelta(days=3)
def load(s):
    u=[];a=start
    while a<end: b=min(a+pd.Timedelta(days=45),end); u.append(bars(s,a.date(),b.date())); a=b+pd.Timedelta(days=1)
    d=pd.concat([z for z in u if len(z)]); return d[~d.index.duplicated()][['o','h','l','c']].sort_index()
def regime(c):
    x=c.diff(); r=100*wild(x.clip(lower=0),14)/wild(x.abs(),14); m=c.rolling(50).mean(); a=(c>m)&r.between(40,80); b=(c<m)&r.between(20,60); return pd.Series(np.where(a&a.shift(fill_value=False),1,np.where(b&b.shift(fill_value=False),-1,0)),index=c.index)
def run(f,rule,off,flt=''):
    if rule=='1D': d=f.groupby(f.index.normalize()).agg(o=('o','first'),h=('h','max'),l=('l','min'),c=('c','last')); lastpos=f.groupby(f.index.normalize()).apply(lambda q:f.index.get_loc(q.index[-1]))
    else:
        k=f.index.floor(rule) if not off else (f.index-pd.Timedelta(off)).floor(rule)+pd.Timedelta(off); g=f.groupby(k); d=g.agg(o=('o','first'),h=('h','max'),l=('l','min'),c=('c','last')); lastpos=pd.Series(np.arange(len(f)),index=k).groupby(level=0).last()
    P=lastpos.values; c=d.c; x=c.diff(); r=100*wild(x.clip(lower=0),14)/wild(x.abs(),14); m=c.rolling(50).mean(); pc=c.shift(); atr=wild(pd.concat([d.h-d.l,(d.h-pc).abs(),(d.l-pc).abs()],axis=1).max(axis=1),14).values
    bu=(c>m)&r.between(40,80); be=(c<m)&r.between(20,60); B2=bu&bu.shift(fill_value=False); S2=be&be.shift(fill_value=False); st=np.where(B2,1,np.where(S2,-1,0)); st[:60]=0
    um,dm=d.h.diff(),-d.l.diff(); T_=wild(pd.concat([d.h-d.l,(d.h-pc).abs(),(d.l-pc).abs()],axis=1).max(axis=1),14); pdi=wild(um.where((um>dm)&(um>0),0),14)/T_; mdi=wild(dm.where((dm>um)&(dm>0),0),14)/T_; adx=wild((100*(pdi-mdi).abs()/(pdi+mdi)).fillna(0),14).values
    q=f.c.groupby([f.index.normalize(),(f.index.hour*60+f.index.minute-(570 if f.index[0].hour>=9 and f.between_time('04:00','09:29').empty else 240))//240]).last(); hr=regime(q).shift().fillna(0); key=pd.MultiIndex.from_arrays([d.index.normalize(),(d.index.hour*60+d.index.minute-(570 if f.between_time('04:00','09:29').empty else 240))//240]); hs=hr.reindex(key).fillna(0).values
    sig=[(i,st[i]) for i in range(60,len(st)-1) if st[i]!=0 and st[i]!=st[i-1] and ('A' not in flt or adx[i]>=20) and ('H' not in flt or hs[i]==st[i])]; h,l,cc=f.h.values,f.l.values,f.c.values; C=c.values; n=len(C)
    def go(i,s):
        e=C[i]; R=1.5*atr[i]; a,b=P[i]+1,P[min(i+200,n-1)]+1; H,Lo=h[a:b],l[a:b]
        if not len(H): return None
        sl=np.nonzero(Lo<=e-R if s>0 else H>=e+R)[0]; sl=sl[0] if len(sl) else 10**9; out=[]
        for t in(1,2,3):
            tp=np.nonzero(H>=e+t*atr[i] if s>0 else Lo<=e-t*atr[i])[0]; tp=tp[0] if len(tp) else 10**9
            z=t/1.5 if tp<sl else -1. if sl<10**9 else s*(cc[b-1]-e)/R; out.append(z-.0004*e/R)
        return s,out[0],out[1],out[2],d.index[i]
    A=[q for q in(go(i,s) for i,s in sig) if q]; mix=[a[0] for a in A]; Q=[q for q in(go(int(G.integers(60,n-2)),int(G.choice(mix))) for _ in range(3000)) if q]; return A,Q
M=['# Cardwell Range Analyze, published defaults, 2 years','','R = the distance to the stop. Break-even win rates before costs: TP1 60%, TP2 43%, TP3 33%.','','| Bars | Symbol | Side | Target | Trades | Win | Avg R | 95% low | 95% high | Random win | Random avg R | Half 1 | Half 2 |','|'+'---|'*13]
def add(tf,s,A,Q,sides=(0,)):
    for sd in sides:
        a=[x for x in A if sd in(0,x[0])]; q=[x for x in Q if sd in(0,x[0])]
        if len(a)<15: continue
        for t in(1,2,3):
            x=np.array([z[t] for z in a]); y=np.array([z[t] for z in q]); lo,hi=np.percentile(x[G.integers(0,len(x),(3000,len(x)))].mean(1),[2.5,97.5]); hf=len(x)//2
            M.append(f"| {tf} | {s} | {['both','long','short'][sd]} | TP{t} | {len(x)} | {100*(x>0).mean():.0f}% | {x.mean():.3f} | {lo:.3f} | {hi:.3f} | {100*(y>0).mean():.0f}% | {y.mean():.3f} | {x[:hf].mean():.3f} | {x[hf:].mean():.3f} |")
D={s:load(s) for s in('MSTR','SPY','QQQ','NVDA','TSLA','AAPL','AMD','COIN','PLTR')}
for tf,rule,off,ext in(('15m all hours','15min',None,True),('15m regular','15min',None,False),('1h regular','60min','30min',False)):
    for flt,nm in(('','no filter'),('H','4h filter'),('A','ADX filter'),('HA','both filters')):
        al,aq=[],[]
        for s,f in D.items():
            A,Q=run(f if ext else f.between_time('09:30','15:59'),rule,off,flt); al+=A; aq+=Q
            if s=='MSTR': add(tf+', '+nm,s,A,Q)
        al.sort(key=lambda a:a[4]); add(tf+', '+nm,'9 symbols',al,aq)
open('research/classics/cardwell_filters.md','w').write('\n'.join(M)); print('\n'.join(M))
