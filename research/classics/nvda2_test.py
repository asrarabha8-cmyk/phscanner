"""Price history of the NVDA 200 calls."""
import math
from scipy.special import ndtr
src=open('research/classics/duration_test.py').read(); exec(src[src.index('import math'):src.index('def one(z)')])

M=[]; px=day('NVDA',start.date(),(pd.Timestamp.now(NY)).date())
for t in('O:NVDA290119C00200000','O:NVDA281215C00200000'):
    p=day(t,start.date(),pd.Timestamp.now(NY).date()); M.append(f"{t} first {p.index[0]} {p.iloc[0]} top {p.max()} {p.idxmax()} low {p.min()} {p.idxmin()} last {p.iloc[-1]} {p.index[-1]}")
    w=p.groupby(np.array([f'{d:%Y-%m}' for d in p.index])); M+=[f"  {k}: first {v.index[0]} {v.iloc[0]:.2f}, last {v.iloc[-1]:.2f}, NVDA {px.get(v.index[0])}" for k,v in w]
open('research/classics/nvda2.md','w').write('\n'.join(M)); print('\n'.join(M))
