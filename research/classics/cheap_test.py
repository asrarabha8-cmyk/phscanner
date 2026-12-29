"""Same signals with cheap contracts (price at most $0.30) against the nearest strike. Fixed before the run (2026-12-29).
Signals: Cardwell XSP 1h (defaults) and the one-night dip on SPY and QQQ. SPY/QQQ contracts, real 5-minute prices.
Cheap contract: the strike whose price at entry is the highest one not above $0.30 (and at least $0.05).
Expiries for Cardwell: the first one after the entry day, and the first at least 7 days away. Dip: the next session.
Exits for Cardwell: index at TP3/stop/35 hours (or the contract's last bar), and the same with a sale at +100% or +200% if seen first.
Dip: next 09:35, and noon with +200%/-50%. Costs: $0.01 a side for prices under $1, else $0.03, plus $1.30.
"Same money": how many cheap contracts one nearest-strike contract would have paid for, and that total result."""
from concurrent.futures import ThreadPoolExecutor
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

slip=lambda p:.01 if p<1 else .03
def chain(sym,cp,D,lo,hi,spot,far):
    j=api(f'{B}/v3/reference/options/contracts',underlying_ticker=sym,contract_type=cp,as_of=str(D),**{'expiration_date.gte':str(lo),'expiration_date.lte':str(hi),'strike_price.gte':spot*(1-far if cp=='put' else .995),'strike_price.lte':spot*(1+far if cp=='call' else 1.005)},limit=1000).get('results') or []
    if not j: return None,[]
    e=min(k['expiration_date'] for k in j); return e,[k for k in j if k['expiration_date']==e]
def pick(ks,D0,t1,t2,spot):
    """bars for the nearest strike and for the cheap one"""
    def px(k):
        q=bars(k['ticker'],D0,t2.date())
        if q.empty: return None
        q=q[(q.index.strftime('%H:%M')<'16:00')]; a=q[(q.index>=t1)&(q.index<=t1+pd.Timedelta(minutes=15))]
        return None if a.empty else (float(a.o.iloc[0]),q)
    near=min(ks,key=lambda k:abs(k['strike_price']-spot)); order=sorted((k for k in ks if (k['strike_price']-spot)*(1 if k['contract_type']=='call' else -1)>=0),key=lambda k:abs(k['strike_price']-spot)); cheap=None
    for i in range(0,len(order),4):
        for k in order[i:i+4]:
            r=px(k)
            if r and r[0]<=.30: cheap=(r,k['strike_price']) if r[0]>=.05 else None; return px(near),cheap
    return px(near),None
def run_(q,t1,t2,target,stop=None):
    e,b=q; en=e+slip(e); w=b[(b.index>=t1+pd.Timedelta(minutes=5))&(b.index<=t2+pd.Timedelta(minutes=30))]; u=w[w.index<t2]
    ex=None
    if target or stop:
        z=u[(u.c>=en*(1+target)+slip(u.c.max() if len(u) else 1))|((u.c<=en*(1-stop)) if stop else False)]
        if len(z): p=float(z.c.iloc[0]); ex=(max(p-slip(p),0))
    if ex is None:
        z=w[w.index>=t2]; p=float(z.o.iloc[0]) if len(z) else float(u.c.iloc[-1]) if len(u) else 0.; ex=max(p-slip(p),0)
    pk=float(u.c.max()) if len(u) else e
    return 100*(ex-en)-1.3,100*en,pk/en-1
def cw(z):
    q,w,mode=z; t0,s,e,a=q; r,t1,t2,h=w; spot=float(f.c.asof(t1)); D=t1.date(); lo=D+pd.Timedelta(days=1 if mode=='next' else 7); E,ks=chain('SPY','call' if s>0 else 'put',D,lo,lo+pd.Timedelta(days=8),spot,.03 if mode=='next' else .07)
    if not ks: return None
    end=pd.Timestamp(E,tz=NY)+pd.Timedelta(hours=15,minutes=50); t=min(t2,end); n,c=pick(ks,D,t1,t,spot)
    if not n or not c: return None
    c,k=c; return dict(d=t1,s=s,mode=mode,far=100*abs(k/spot-1),near=run_(n,t1,t,None),cheap=run_(c,t1,t,None),c100=run_(c,t1,t,1.),c200=run_(c,t1,t,2.))
S0,_=sigs(''); J=[(q,w,m) for q in S0 if (w:=follow(*q,3)) for m in('next','week')]
with ThreadPoolExecutor(12) as ex: A=[r for r in ex.map(cw,J) if r]
print('cardwell',len(J),len(A),flush=True)
def dip(z):
    s,D,X,spot=z; t1=pd.Timestamp(D,tz=NY)+pd.Timedelta(hours=15,minutes=55); E,ks=chain(s,'call',D,X,X,spot,.03)
    if not ks: return None
    noon=pd.Timestamp(X,tz=NY)+pd.Timedelta(hours=12); t=pd.Timestamp(X,tz=NY)+pd.Timedelta(hours=9,minutes=35); n,c=pick(ks,D,t1,noon+pd.Timedelta(hours=1),spot)
    if not n or not c: return None
    c,k=c; return dict(d=t1,far=100*abs(k/spot-1),near=run_(n,t1,t,None),cheap=run_(c,t1,t,None),nn=run_(n,t1,noon,2.,.5),cn=run_(c,t1,noon,2.,.5))
Z=[]
for s in('SPY','QQQ'):
    dl=yf.download(s,start='2023-06-01',auto_adjust=False,progress=False); dl.columns=[c[0] if isinstance(c,tuple) else c for c in dl.columns]; c=dl.Close; D=[i.date() for i in dl.index]; g=load(s).between_time('09:30','15:59')
    for i in range(210,len(D)-1):
        d=g[(g.index>=pd.Timestamp(D[i],tz=NY))&(g.index<pd.Timestamp(D[i],tz=NY)+pd.Timedelta(days=1))]
        if len(d)!=78: continue
        p=float(d.c.iloc[75]); y_=c.iloc[:i+1].copy(); y_.iloc[-1]=p; x=y_.diff(); a1,b1=wild(x.clip(lower=0),2).iloc[-1],wild(-x.clip(upper=0),2).iloc[-1]
        if p>y_.iloc[-200:].mean() and 100*a1/(a1+b1)<10: Z.append((s,D[i],D[i+1],float(d.c.iloc[76])))
with ThreadPoolExecutor(12) as ex: P=[r for r in ex.map(dip,Z) if r]
print('dip',len(Z),len(P),flush=True)
ci=lambda x:np.percentile(x[G.integers(0,len(x),(4000,len(x)))].mean(1),[2.5,97.5])
M=['# Contracts at $0.30 or less against the nearest strike','','| Signal | Expiry | Contract | Exit | Trades | Win | Lost 80% or more | Avg price $ | Distance % | Avg $ | 95% low | 95% high | Avg % | Without the best 5% $ | Half 1 | Half 2 | Best | Max DD | Median peak % | Peak over +100% | Same money avg $ |','|'+'---|'*21]
def row(a,b,c,e,R,key,near='near'):
    x=np.array([r[key][0] for r in R]); k=np.array([r[key][1] for r in R]); pk=np.array([r[key][2] for r in R]); lo,hi=ci(x); h=len(x)//2; cu=np.r_[0,x.cumsum()]; sm=np.mean([r[key][0]*np.floor(r[near][1]/r[key][1]) if key not in('near','nn') else r[key][0] for r in R])
    M.append(f"| {a} | {b} | {c} | {e} | {len(x)} | {100*(x>0).mean():.0f}% | {100*(x<=-.8*k).mean():.0f}% | {k.mean():.0f} | {np.mean([r['far'] for r in R]) if key not in('near','nn') else 0:.1f} | {x.mean():.1f} | {lo:.1f} | {hi:.1f} | {100*x.sum()/k.sum():.0f}% | {np.sort(x)[:-max(1,round(.05*len(x)))].mean():.1f} | {x[:h].mean():.1f} | {x[h:].mean():.1f} | {x.max():.0f} | {(np.maximum.accumulate(cu)-cu).max():.0f} | {100*np.median(pk):.0f} | {100*(pk>=1).mean():.0f}% | {sm:.0f} |")
for m,nm in(('next','next session'),('week','7+ days')):
    for sd,sn in((0,'all'),(1,'BUY'),(-1,'SELL')):
        R=sorted([r for r in A if r['mode']==m and sd in(0,r['s'])],key=lambda r:r['d'])
        if len(R)<10: continue
        row(f'Cardwell {sn}',nm,'nearest strike','TP3/stop',R,'near'); row(f'Cardwell {sn}',nm,'<=0.30','TP3/stop',R,'cheap')
        if sd==0: row('Cardwell all',nm,'<=0.30','or +100%',R,'c100'); row('Cardwell all',nm,'<=0.30','or +200%',R,'c200')
P.sort(key=lambda r:r['d'])
for key,c,e in(('near','nearest strike','09:35'),('cheap','<=0.30','09:35'),('nn','nearest strike','noon rule'),('cn','<=0.30','noon rule')): row('Dip','next session',c,e,P,key)
open('research/classics/cheap.md','w').write('\n'.join(M)); print('\n'.join(M))
