"""Outer bounds from prices on public observations. No LP input or optimizer.

Units are cents for stocks and sums of daily stocks. Each receipt is
multiplied by 3650000 so that a one-cent loan at one basis point for one
day contributes one. All displayed rationals come from exact integers.
"""
from paths import *
from fractions import Fraction
import json
K=10**8
D=3650000
E=[index('2023-'+s) for s in ('03-31','06-30','09-30')]
B=(43538,87691,102050)
T=2*W+R
A=T+76                          # 76 zero prices reserved in the file format
L=A+R
def price(name):
    z=json.loads((Path('certs')/(name+'.json')).read_bytes())
    assert z['scale']==10**12
    p=[0]*(L+len(z['extra']))
    for j,x in z['nz']:
        assert type(j)==type(x)==int and x and 0<=j<len(p) and not p[j]
        p[j]=x
    assert not any(p[T:A])
    if name!='delay_check':assert all(j in (0,1) for k,j in z['extra'])
    else:assert z['extra']==[['ba',1],['ba',2]]
    return z,p
def bound(name,cent_reserved=False):
    z,p=price(name)
    rate,delay=z['rate'],z['delay']; f0=receivership+delay
    assert delay in (0,1) and type(rate)==int
    # Indicator on close d and on all seven closes ending at d.
    expected={'d0_98':(98,0),'d0_102':(102,0),'d1_103':(103,1),'d1_105':(105,1),'delay_check':(100,1)}
    assert expected[name]==(rate,delay)
    end=settled if name=='delay_check' else index('2023-07-06')
    m=len(week)*7
    h=[p[W+d//7]+(p[d//7] if d%7==6 else 0) for d in range(m)]
    b=[0]*m;inc=[0]*m;bank=[0]*m
    for i,(d,_,_) in enumerate(reports):
        if d>=m:assert p[2*W+i]==p[A+i]==0
        else:b[d]+=p[2*W+i]
        for u in range(min(m,d)):inc[u]+=p[A+i]
    obs=ranges('rounded')
    assert len(obs)==T+R
    weights=p[:T]+p[A:L]
    for (k,j),x in zip(z['extra'],p[L:]):
        q=E[j]
        if k=='ba':
            n=q-index('2023-03-13')+1
            obs.append(((B[j]*K-K//2)*n,(B[j]*K+K//2)*n))
            for u in range(q+1):b[u]+=x
        else:
            # This row has a positive price: only the indicated lower bound is used.
            assert k=='fs' and j==1 and x>0 and name!='delay_check'
            u=[0,13761,11276][j]
            bank[q]+=x;obs.append((u*K-K//2,u*K+K//2))
        weights.append(x)
    assert all(not any(a[end:]) for a in (h,b,inc,bank))
    low=sum(min(w*x,w*y) for w,(x,y) in zip(weights,obs))
    price_sensitivity=sum(abs(w) for w in p[A:L])
    # Check monotonicity of the price of *every* allowed date, before taking maxima.
    s=[sum(inc[f0:d]) for d in range(f0,settled+1)]
    high=rate in (102,105)
    assert max(s)<=0 if high else min(s)>=0
    # Within a group each cent has the same date scores. Grouping changes no maximum.
    # The default proof even lets the last cent go before the reported final date.
    count=0;upper=0
    for (o,f,r,fr,*_),ids in bundles('witness'):
        if o>=end:continue
        v=0;peak=None
        for d in range(o,min(end,f)):
            extra=bool(fr and d>=receivership)
            v+=b[d]+(bank[d] if extra else h[d])+inc[d]*(r+rate*(extra and d>=f0))
            if business(d+1) or d+1==end:
                # After the last priced day all exit choices have the same value.
                peak=v if peak is None else max(v,peak)
                count+=1
        keep=len(ids) if cent_reserved else 0
        upper+=(bundle_mass(ids)-keep)*peak+keep*v
    margin=Fraction(low-upper,K*z['scale'])
    # Extra dollars of symmetric tolerance per receipt, holding other bands fixed.
    toler=Fraction(low-upper,100*D*price_sensitivity)
    return margin,toler,count
def results():
    for name in ('d0_98','d0_102','d1_103','d1_105','delay_check'):
        y,b,n=bound(name)
        assert y>0
        yield name,y,b,n
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    for name,y,b,n in results():print(name,f'{y:.9f}',f'{b:.4f}',n)
