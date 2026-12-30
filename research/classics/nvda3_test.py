"""NVDA: visits 80 first, or rises from 140. Real option prices today, then plans of $3,000 through each path (model values later)."""
import math
from scipy.special import ndtr
src=open('research/classics/duration_test.py').read(); exec(src[src.index('import math'):src.index('def one(z)')])
def get(t,**k):
    for i in range(3):
        try:
            z=yf.download(t,start='2000-01-01',auto_adjust=False,actions=True,progress=False,**k)
            if len(z): z.columns=[c[0] if isinstance(c,tuple) else c for c in z.columns]; return z
        except Exception as e: print(t,e)
        time.sleep(3)
    return None
rf=(get('^IRX').Close/100).clip(lower=0)
def Nc(x): return .5*(1+math.erf(x/2**.5))
def bs(S,K,v,t,r,q):
    if t<=0: return max(S-K,0.)
    a=v*math.sqrt(t); d=(math.log(S/K)+(r-q+.5*v*v)*t)/a; return S*math.exp(-q*t)*Nc(d)-K*math.exp(-r*t)*Nc(d-a)
def rsi(c,n=14):
    d=c.diff(); u=d.clip(lower=0).ewm(alpha=1/n,adjust=False).mean(); l=(-d.clip(upper=0)).ewm(alpha=1/n,adjust=False).mean(); r=100*u/(u+l); r.iloc[:3*n]=np.nan; return r

td=pd.Timestamp.now(NY).date(); q=float(day('NVDA',(end-pd.Timedelta(days=6)).date(),td).iloc[-1]); r0=float(rf.iloc[-1]); M=[f'# NVDA two paths','',f'NVDA {q}','']
def px(e,cp,K):
    t=f"O:NVDA{pd.Timestamp(e):%y%m%d}{cp}{int(K*1000):08d}"; p=day(t,(end-pd.Timedelta(days=9)).date(),td); return (float(p.iloc[-1]),p.index[-1]) if len(p) else (np.nan,None)
def iv(p,K,T,cp):
    p=p if cp=='C' else p+q-K*math.exp(-r0*T); lo,hi=.05,2
    for _ in range(60):
        m=(lo+hi)/2; lo,hi=(m,hi) if bs(q,K,m,T,r0,0)<p else (lo,m)
    return lo
ex=sorted({k['expiration_date'] for k in api(f'{B}/v3/reference/options/contracts',underlying_ticker='NVDA',contract_type='put',strike_price=100,limit=1000,**{'expiration_date.gte':str(end.date()+pd.Timedelta(days=80))}).get('results') or []}); M.append('Expiries '+' '.join(ex)); Q={}
near=min(ex,key=lambda e:abs((pd.Timestamp(e).date()-td).days-180)); far='2029-01-19'
for e,cp,Ks in((far,'C',(100,120,140,160,180,200,250)),(far,'P',(80,100)),(near,'P',(80,90,100,110,120,130,140)),(near,'C',(140,))):
    T=(pd.Timestamp(e).date()-td).days/365
    for K in Ks:
        p,d=px(e,cp,K); Q[e,cp,K]=p; M.append(f'{e} {cp}{K}: {100*p:.0f}$ ({d}) iv {100*iv(p,K,T,cp):.0f}%' if p==p else f'{e} {cp}{K}: none')
Tn=(pd.Timestamp(near).date()-td).days/365; TF=(pd.Timestamp(far).date()-td).days/365; c=lambda S,K,v,T:max(bs(S,K,v,T,r0,0),0); BUD=3000
def plan(name,low,final):
    """value at the end of the far contract; low = price at the near expiry (None: no dip)"""
    lo=.60; t2=TF-Tn; calls=lambda usd,S,K,v,T:usd/(100*c(S,K,v,T)*1.03)       # contracts, fractions allowed for the comparison
    f=lambda K:max(final-K,0)*100; dip=low is not None and low<=85
    if name.startswith('all'): K=int(name.split()[1]); return BUD/(100*Q[far,'C',K]*1.03)*f(K)
    if name=='wait for 80': return calls(BUD,low,low,lo,t2)*f(low) if dip else BUD
    if name=='half now, half at 80': return BUD/2/(100*Q[far,'C',140]*1.03)*f(140)+(calls(BUD/2,low,low,lo,t2)*f(low) if dip else BUD/2)
    if name=='thirds 140/110/80':
        a=BUD/3; v=a/(100*Q[far,'C',140]*1.03)*f(140); return v+(calls(a,110,110,.52,TF-Tn/2)*f(110)+calls(a,low,low,lo,t2)*f(low) if dip else 2*a)
    if name.startswith('call + put spread'):
        kl=120; ks=80; d=(Q[near,'P',kl]-Q[near,'P',ks])*1.06; n=.25*BUD/(100*d); v=.75*BUD/(100*Q[far,'C',140]*1.03)*f(140); s=low if low is not None else final; g=n*100*(max(kl-s,0)-max(ks-s,0)); return v+(calls(g,low,low,lo,t2)*f(low) if dip and g>0 else g)
P=[('no dip, ends 250',None,250),('no dip, ends 200',None,200),('dips to 80, ends 250',80,250),('dips to 80, ends 160',80,160),('dips to 80, stays 80',80,80),('stays 140',140,140)]
M+=['','| Plan ($3,000) | '+' | '.join(p[0] for p in P)+' |','|'+'---|'*7]
for n in('all 140','all 200','wait for 80','half now, half at 80','thirds 140/110/80','call + put spread 120/80'):
    M.append(f'| {n} | '+' | '.join(f'{plan(n,l,x):.0f}' for _,l,x in P)+' |')
M+=['',f'near {near}, 120/80 put spread {100*(Q[near,"P",120]-Q[near,"P",80]):.0f}$ pays 4000$; call 140 at 80 on the dip worth {100*c(80,140,.6,TF-Tn):.0f}$, call 200 {100*c(80,200,.6,TF-Tn):.0f}$; new 80 call then {100*c(80,80,.6,TF-Tn):.0f}$']
z=get('NVDA').Close.dropna()['2005':]; o=[]
for i in range(0,len(z)-500,5):
    w=z.iloc[i:i+500]/z.iloc[i]; hit=w<=80/q; k=int(hit.values.argmax()) if hit.any() else None; o.append((k is not None,w.max()>=200/q,(w.iloc[k:].max()>=200/q) if k is not None else np.nan))
o=pd.DataFrame(o,columns=['dip','up','after'],dtype=float); M.append(f'History two years: fell to the same depth {100*o.dip.mean():.0f}%, reached +{100*(200/q-1):.0f}% {100*o.up.mean():.0f}%, after such a dip reached it within the two years {100*o.after.mean():.0f}%')
open('research/classics/nvda3.md','w').write('\n'.join(M)); print('\n'.join(M))
