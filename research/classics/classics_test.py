"""Classic book setups held for the same day, 1 day or 2 days. Rules fixed before the first run (2026-12-29).

Data: daily SPY and QQQ from Yahoo since inception. Development: before 2013. Holdout: 2013 onward.
Horizons: D0 = entry day's close, D1 = next close, D2 = second close. Close-entry setups have D1 and D2 (+ next open, N).
PASS (per setup and horizon, on SPY): average excess over the same-direction average day is > 0 with one-sided
p < 0.05 in BOTH periods, the pooled p survives Benjamini-Hochberg 5% over all tests, and QQQ holdout excess > 0.
OPTION: at-the-money contract priced with Black-Scholes at VIX (VXN for QQQ) + $0.03, held to its intrinsic value
at the exit close. This is an approximation; only real contract prices can confirm it.
Breakout days that touch both sides are counted as a full stop-out (daily bars cannot show the order).
"""
import math, json, numpy as np, pandas as pd, yfinance as yf
COST=.0002; SPLIT='2013-01-01'; rng=np.random.default_rng(7)
N=lambda x:.5*(1+math.erf(x/2**.5))
def get(s):
    d=yf.download(s,period='max',auto_adjust=True,progress=False)
    d.columns=[c[0] if isinstance(c,tuple) else c for c in d.columns]
    return d[['Open','High','Low','Close']].dropna()
def wild(x,n): return x.ewm(alpha=1/n,adjust=False).mean()
def setups(d,v):
    o,h,l,c=d.Open,d.High,d.Low,d.Close; pc=c.shift(); r=h-l; S={}   # close-entry: name->signal +1/-1/0 at close
    x=c.diff(); up=x.clip(lower=0); dn=-x.clip(upper=0)
    rsi=100*wild(up,2)/(wild(up,2)+wild(dn,2)); m200=c.rolling(200).mean(); bull=c>m200; m5=c.rolling(5).mean()
    sg=lambda a,b=None:a.astype(int)-(b.astype(int) if b is not None else 0)
    S['Connors RSI2<10']=sg(bull&(rsi<10),~bull&(rsi>90)&m200.notna())
    S['Connors RSI2<10 long only']=sg(bull&(rsi<10))
    S['Connors RSI2<5 long only']=sg(bull&(rsi<5))
    S['Connors cumulative RSI']=sg(bull&(rsi+rsi.shift()<45))
    S['Connors Double 7']=sg(bull&(c<=c.rolling(7).min()))
    S['Connors 3 lower closes']=sg(bull&(x<0)&(x.shift()<0)&(x.shift(2)<0))
    S['Connors VIX stretch 5%']=sg(bull&(v>1.05*v.rolling(10).mean()))
    ibs=(c-l)/r.replace(0,np.nan); S['Weak close IBS<0.2']=sg(bull&(ibs<.2))
    mo=pd.Series(d.index.dayofweek==0,d.index); S['Turnaround Tuesday']=sg(mo&(c<pc))
    k=pd.Series(d.index.to_period('M'),d.index); last=(k!=k.shift(-1)); last.iloc[-1]=False
    S['Turn of month']=sg(last)
    S['Livermore/Donchian 20 breakout']=sg(c>h.shift().rolling(20).max(),c<l.shift().rolling(20).min())
    S['Darvas 52-week high']=sg((c>h.shift().rolling(252).max()))
    # Ichimoku 9/26/52, cloud shifted 26
    mid=lambda n:(h.rolling(n).max()+l.rolling(n).min())/2
    tk,kj=mid(9),mid(26); A=((tk+kj)/2).shift(26); B=mid(52).shift(26); top=np.maximum(A,B); bot=np.minimum(A,B)
    xu=(tk>kj)&(tk.shift()<=kj.shift()); xd=(tk<kj)&(tk.shift()>=kj.shift())
    S['Ichimoku TK cross with cloud']=sg(xu&(c>top),xd&(c<bot))
    S['Ichimoku cloud breakout']=sg((c>top)&(pc<=top.shift()),(c<bot)&(pc>=bot.shift()))
    S['Ichimoku full alignment']=sg((c>top)&(tk>kj)&(c>c.shift(26)),(c<bot)&(tk<kj)&(c<c.shift(26)))
    S['Ichimoku Kijun bounce']=sg((c>top)&(l<=kj)&(c>kj)&(c>o),(c<bot)&(h>=kj)&(c<kj)&(c<o))
    # Nison candles
    b=(c-o).abs(); dtr=c<c.shift(5); utr=c>c.shift(5)
    S['Nison engulfing']=sg((c>o)&(pc<o.shift())&(c>=o.shift())&(o<=pc)&dtr,(c<o)&(pc>o.shift())&(c<=o.shift())&(o>=pc)&utr)
    lo=np.minimum(o,c)-l; hi=h-np.maximum(o,c)
    S['Nison hammer / star']=sg((lo>=2*b)&(hi<=.1*r)&dtr,(hi>=2*b)&(lo<=.1*r)&utr)
    mac=c.ewm(span=12,adjust=False).mean()-c.ewm(span=26,adjust=False).mean(); q=mac.ewm(span=9,adjust=False).mean()
    S['Appel MACD cross']=sg((mac>q)&(mac.shift()<=q.shift()),(mac<q)&(mac.shift()>=q.shift()))
    m20=c.rolling(20).mean(); sd=c.rolling(20).std(); bw=sd/m20
    S['Bollinger squeeze break']=sg((bw.shift()<=bw.shift().rolling(126).min())&(c>m20+2*sd),(bw.shift()<=bw.shift().rolling(126).min())&(c<m20-2*sd))
    S['Raschke 80-20 (next day)']=sg(((o-l)/r>.8)&(ibs<.2),((o-l)/r<.2)&(ibs>.8))
    # intraday entries: name -> (long level, short level) orders for day i, known before/at the open of i
    na=pd.Series(np.nan,d.index); T={}
    nr7=(r<=r.rolling(7).min()).shift(fill_value=False); H,L=h.shift(),l.shift()
    T['Crabel NR7 breakout']=(H.where(nr7),L.where(nr7))
    idn=((r<=r.rolling(4).min())&(h<H)&(l>L)).shift(fill_value=False)
    T['Raschke/Crabel ID-NR4 breakout']=(H.where(idn),L.where(idn))
    st=np.minimum(h-o,o-l).rolling(10).mean().shift(); T['Crabel ORB stretch']=(o+st,o-st)
    T['Crabel ORB stretch after NR7']=((o+st).where(nr7),(o-st).where(nr7))
    T['Williams volatility breakout 0.5']=(o+.5*r.shift(),o-.5*r.shift())
    T['Williams Oops']=(L.where(o<L),H.where(o>H))
    l20=l.shift(2).rolling(20).min(); h20=h.shift(2).rolling(20).max()
    ageL=l.shift(2).rolling(20).apply(lambda a:len(a)-1-np.argmin(a),raw=True); ageH=h.shift(2).rolling(20).apply(lambda a:len(a)-1-np.argmax(a),raw=True)
    T['Raschke Turtle Soup +1']=(l20.where((pc<=l20)&(ageL>=2)&(o<l20)),h20.where((pc>=h20)&(ageH>=2)&(o>h20)))
    tr=pd.concat([r,(h-pc).abs(),(l-pc).abs()],axis=1).max(axis=1); um,dm=h.diff(),-l.diff()
    a=wild(tr,14); pdi=wild(um.where((um>dm)&(um>0),0),14)/a; mdi=wild(dm.where((dm>um)&(dm>0),0),14)/a
    adx=wild(100*(pdi-mdi).abs()/(pdi+mdi),14); e=c.ewm(span=20,adjust=False).mean(); g=(adx>30)&(adx>adx.shift(3))
    T['Raschke Holy Grail']=(H.where((g&(pdi>mdi)&(l<=e)&(L>e.shift())).shift(fill_value=False)),L.where((g&(mdi>pdi)&(h>=e)&(H<e.shift())).shift(fill_value=False)))
    return S,T
def bs(s,vol,t,sd):   # at the money, zero rate
    return s*(2*N(vol*math.sqrt(t/252)/2)-1)+.03
def trades(d,v):
    S,T=setups(d,v); o,h,l,c=[d[k].values for k in('Open','High','Low','Close')]; vv=v.values/100; n=len(d); out={}
    def opt(e,x,sd,vol,t):
        p=bs(e,vol,t,sd); return max(sd*(x-e),0)/p-1
    for k,s in S.items():
        s=s.values
        for hz,j,t in(('N',1,None),('D1',1,1),('D2',2,2)):
            R=[]
            for i in np.nonzero(s)[0]:
                if i<252 or i+j>=n: continue
                x=o[i+1] if hz=='N' else c[i+j]; R.append((i,s[i],s[i]*(x/c[i]-1)-COST,opt(c[i],x,s[i],vv[i],t) if t else np.nan))
            out[k,hz]=R
    for k,(a,b) in T.items():
        a,b=a.values,b.values
        for hz,j,t in(('D0',0,.6),('D1',1,1.6),('D2',2,2.6)):
            R=[]
            for i in range(252,n-j):
                up=a[i]==a[i] and h[i]>=a[i]; dn=b[i]==b[i] and l[i]<=b[i]
                if not(up or dn): continue
                if up and dn: R.append((i,0,-(abs(a[i]-b[i])/o[i])-COST,-.6)); continue
                sd=1 if up else -1; e=max(o[i],a[i]) if up else min(o[i],b[i])
                R.append((i,sd,sd*(c[i+j]/e-1)-COST,opt(e,c[i+j],sd,vv[i-1],t)))
            out[k,hz]=R
    c0=pd.Series(c); base={'N':pd.Series(o).shift(-1)/c0-1,'D1':c0.shift(-1)/c0-1,'D2':c0.shift(-2)/c0-1}
    return out,{k:x.values for k,x in base.items()}
def pv(x):
    if len(x)<20 or x.std()==0: return 1.
    return 1-N(x.mean()/(x.std(ddof=1)/len(x)**.5))
res={}; bl=[]
for s,vs in(('SPY','^VIX'),('QQQ','^VXN')):
    d=get(s); v=get(vs).Close.reindex(d.index).ffill().bfill(); out,base=trades(d,v); cut=d.index.searchsorted(pd.Timestamp(SPLIT))
    c=d.Close.values; vv=v.values/100
    for t in(1,2):
        z=np.array([[max(sd*(c[i+t]-c[i]),0)/bs(c[i],vv[i],t,sd)-1 for sd in(1,-1)] for i in range(252,len(c)-t)]); m=cut-252
        bl.append(f"- {s} buy every day, {t}-day contract: call dev {100*z[:m,0].mean():.0f}% / holdout {100*z[m:,0].mean():.0f}%; put dev {100*z[:m,1].mean():.0f}% / holdout {100*z[m:,1].mean():.0f}%")
    print(s,d.index[0].date(),d.index[-1].date(),len(d))
    for (k,hz),R in out.items():
        if not R: continue
        i=np.array([q[0] for q in R]); sd=np.array([q[1] for q in R]); r=np.array([q[2] for q in R]); op=np.array([q[3] for q in R]); H=i>=cut
        ex=r.copy()
        b=base[hz] if hz in base and not np.isnan(base[hz]).all() else None
        mu=[0,0] if b is None else [np.nanmean(b[252:cut]),np.nanmean(b[cut:])]
        ex=r-sd*np.where(H,mu[1],mu[0])
        f=lambda m:dict(n=int(m.sum()),win=float((r[m]>0).mean()*100) if m.any() else 0,avg=float(r[m].mean()*100) if m.any() else 0,ex=float(ex[m].mean()*100) if m.any() else 0,p=pv(ex[m]),opt=float(np.nanmean(op[m])*100) if m.any() and hz!='N' else None)
        res[s,k,hz]=dict(dev=f(~H),hold=f(H),p=pv(ex))
K=[k for k in res if k[0]=='SPY']; ps=sorted(res[k]['p'] for k in K); M=len(ps); thr=max([p for q,p in enumerate(ps,1) if p<=.05*q/M],default=0)
L=['# Classic book setups on SPY and QQQ, same day to 2 days','',f'Run {pd.Timestamp.now().date()}. Rules fixed before the run. {M} tests on SPY. BH threshold p<={thr:.4f}.','','Excess = average minus the same-direction average day. Option = approximate at-the-money contract return.','']+bl+['','| Setup | Exit | SPY dev n | win | avg% | excess% | p | option% | SPY holdout n | win | avg% | excess% | p | option% | QQQ holdout avg% | excess% | option% | Verdict |','|'+'---|'*18]
g=lambda x:'' if x is None else f'{x:.0f}'
for k in sorted(K,key=lambda k:res[k]['p']):
    a,b=res[k]['dev'],res[k]['hold']; q=res.get(('QQQ',)+k[1:],{}).get('hold',dict(avg=0,ex=0,opt=None))
    ok=a['ex']>0 and b['ex']>0 and a['p']<.05 and b['p']<.05 and res[k]['p']<=thr and q['ex']>0
    L.append(f"| {k[1]} | {k[2]} | {a['n']} | {a['win']:.0f} | {a['avg']:.3f} | {a['ex']:.3f} | {a['p']:.3f} | {g(a['opt'])} | {b['n']} | {b['win']:.0f} | {b['avg']:.3f} | {b['ex']:.3f} | {b['p']:.3f} | {g(b['opt'])} | {q['avg']:.3f} | {q['ex']:.3f} | {g(q['opt'])} | {'PASS' if ok else 'FAIL'} |")
open('research/classics/results.md','w').write('\n'.join(L)); print('\n'.join(L))
