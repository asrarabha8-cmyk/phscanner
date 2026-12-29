"""Cardwell Range Analyze on XSP, 1-hour bars, regular hours, all four filter settings. Fixed before the run (2026-12-29).
Index prices: S&P 500 hourly from Yahoo divided by 10 (= XSP). Exits checked on SPY 5-minute bars moved to the XSP level at entry, stop first.
Contracts: at the signal close (next 5-minute bar) buy the nearest strike, call for BUY and put for SELL, first expiry at least 7 days away;
sell when the index reaches the stop or the target, or after 35 trading hours at the latest. XSP contracts when they traded, and SPY contracts as a check.
Costs: $0.03 (XSP $0.05) each side plus $1.30."""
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
        return s,out[0],out[1],out[2],d.index[i],i,e,R
    A=[q for q in(go(i,s) for i,s in sig) if q]; mix=[a[0] for a in A]; Q=[q for q in(go(int(G.integers(60,n-2)),int(G.choice(mix))) for _ in range(3000)) if q]; return A,Q

f=load('SPY').between_time('09:30','15:59'); f['v']=0
y=yf.download('^GSPC',period='730d',interval='1h',auto_adjust=False,progress=False); y.columns=[(c[0] if isinstance(c,tuple) else c)[0].lower() for c in y.columns]; y=y.loc[:,~y.columns.duplicated()][['o','h','l','c']].dropna(); y.index=y.index.tz_convert(NY); y=y.between_time('09:30','15:30')/10
print('index bars',len(y),y.index[0],y.index[-1],flush=True)
fi,fc,fh,fl=f.index,f.c.values,f.h.values,f.l.values
def sigs(flt):
    d=y; c=d.c; x=c.diff(); r=100*wild(x.clip(lower=0),14)/wild(x.abs(),14); m=c.rolling(50).mean(); pc=c.shift(); T_=wild(pd.concat([d.h-d.l,(d.h-pc).abs(),(d.l-pc).abs()],axis=1).max(axis=1),14); st=regime(c)
    um,dm=d.h.diff(),-d.l.diff(); pdi=wild(um.where((um>dm)&(um>0),0),14)/T_; mdi=wild(dm.where((dm>um)&(dm>0),0),14)/T_; adx=wild((100*(pdi-mdi).abs()/(pdi+mdi)).fillna(0),14)
    k=[d.index.normalize(),(d.index.hour*60+d.index.minute-570)//240]; hs=regime(c.groupby(k).last()).shift().fillna(0).reindex(pd.MultiIndex.from_arrays(k)).values
    v=st.values; return [(d.index[i],int(v[i]),float(c.iloc[i]),float(T_.iloc[i])) for i in range(110,len(v)) if v[i]!=0 and v[i]!=v[i-1] and ('A' not in flt or adx.iloc[i]>=20) and ('H' not in flt or hs[i]==v[i])], T_
def follow(t0,s,e,a,T):
    end_t=min(t0+pd.Timedelta(minutes=60),t0.normalize()+pd.Timedelta(hours=16)); b=fi.searchsorted(end_t)          # first 5m bar after the signal bar
    if b>=len(fi)-1 or b==0: return None
    q=fc[b-1]/e; hi=fh[b:b+420]/q; lo=fl[b:b+420]/q; R=1.5*a          # 420 five-minute bars = 35 hours
    sl=np.nonzero(lo<=e-R if s>0 else hi>=e+R)[0]; tp=np.nonzero(hi>=e+T*a if s>0 else lo<=e-T*a)[0]; sl=sl[0] if len(sl) else 10**9; tp=tp[0] if len(tp) else 10**9; k=min(sl,tp,len(hi)-1)
    r=T/1.5 if tp<sl else -1. if sl<10**9 else s*(fc[b+k]/q-e)/R; return r-.0004*e/R,fi[b],fi[min(b+k+1,len(fi)-1)],k*5/60
O={}
def contract(sym,t1,t2,s,e):
    key=(sym,t1,t2,s)
    if key in O: return O[key]
    O[key]=None; D0=t1.date(); spot=e if sym=='XSP' else float(f.c.asof(t1)); cp='call' if s>0 else 'put'
    j=api(f'{B}/v3/reference/options/contracts',underlying_ticker=sym,contract_type=cp,as_of=str(D0),**{'expiration_date.gte':str(D0+pd.Timedelta(days=7)),'expiration_date.lte':str(D0+pd.Timedelta(days=15)),'strike_price.gte':spot-3,'strike_price.lte':spot+3},limit=1000).get('results') or []
    if not j: return None
    x0=min(k['expiration_date'] for k in j); k=min((k for k in j if k['expiration_date']==x0),key=lambda k:abs(k['strike_price']-spot)); q=bars(k['ticker'],D0,t2.date())
    if q.empty: return None
    a=q[(q.index>=t1)&(q.index<=t1+pd.Timedelta(minutes=30))]; z=q[(q.index>=t2)&(q.index<=t2+pd.Timedelta(minutes=60))]; z2=q[(q.index>t1)&(q.index<=t2)]
    if a.empty or (z.empty and z2.empty): return None
    sl=.05 if sym=='XSP' else .03; en=float(a.o.iloc[0])+sl; ex=max((float(z.o.iloc[0]) if len(z) else float(z2.c.iloc[-1]))-sl,0); O[key]=(100*(ex-en)-1.3,100*en); return O[key]
ci=lambda x:np.percentile(x[G.integers(0,len(x),(4000,len(x)))].mean(1),[2.5,97.5])
M=['# Cardwell Range Analyze on XSP, 1-hour bars','',f'{y.index[0].date()} to {y.index[-1].date()}. Break-even before costs: TP1 60%, TP2 43%, TP3 33%.','','| Filters | Side | Target | Trades | Win | Avg R | 95% low | 95% high | Random win | Random avg R | Half 1 | Half 2 | Avg hours held |','|'+'---|'*13]; N=['','## Real contracts','','| Filters | Side | Target | Contract | Trades (missing) | Win | Avg $ | 95% low | 95% high | Avg price $ | Half 1 | Half 2 | Worst | Max DD |','|'+'---|'*14]
_,T_=sigs(''); base=[(y.index[i],float(y.c.iloc[i]),float(T_.iloc[i])) for i in range(110,len(y)-1)]
for flt,nm in(('','none'),('H','4h'),('A','ADX'),('HA','both')):
    S0,_=sigs(flt)
    for sd,sn in((0,'both'),(1,'BUY'),(-1,'SELL')):
        S_=[q for q in S0 if sd in(0,q[1])]
        if len(S_)<10: continue
        for T in(1,2,3):
            R=[(q,w) for q in S_ if (w:=follow(*q,T))]; x=np.array([w[0] for _,w in R]); lo,hi=ci(x); mix=[q[1] for q in S_]; Q=np.array([w[0] for w in(follow(b[0],int(G.choice(mix)),b[1],b[2],T) for b in(base[int(G.integers(len(base)))] for _ in range(1500))) if w]); h=len(x)//2
            M.append(f"| {nm} | {sn} | TP{T} | {len(x)} | {100*(x>0).mean():.0f}% | {x.mean():.3f} | {lo:.3f} | {hi:.3f} | {100*(Q>0).mean():.0f}% | {Q.mean():.3f} | {x[:h].mean():.3f} | {x[h:].mean():.3f} | {np.mean([w[3] for _,w in R]):.0f} |")
            if T==1 or (nm not in('none','both')): continue
            for sym in('XSP','SPY'):
                C=[contract(sym,w[1],w[2],q[1],q[2]) for q,w in R]; ok=[c for c in C if c]
                if len(ok)<10: N.append(f"| {nm} | {sn} | TP{T} | {sym} | {len(ok)} ({len(C)-len(ok)}) | too few |"); continue
                p=np.array([c[0] for c in ok]); lo,hi=ci(p); h=len(p)//2; cu=np.r_[0,p.cumsum()]
                N.append(f"| {nm} | {sn} | TP{T} | {sym} | {len(p)} ({len(C)-len(ok)}) | {100*(p>0).mean():.0f}% | {p.mean():.1f} | {lo:.1f} | {hi:.1f} | {np.mean([c[1] for c in ok]):.0f} | {p[:h].mean():.1f} | {p[h:].mean():.1f} | {p.min():.0f} | {(np.maximum.accumulate(cu)-cu).max():.0f} |")
open('research/classics/cardwell_xsp.md','w').write('\n'.join(M+N)); print('\n'.join(M+N))
