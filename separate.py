"""Exact separation over an interval of receiver spreads."""
from paths import *
from fractions import Fraction
import json,sys

def prices(z):
    mode=z['mode']
    limits=ranges(mode)
    p=z['pi'];eps=z['scale']
    assert len(p)==len(limits) and type(eps)==int and eps>0 and all(type(i)==int for i in p)
    # inf p dot observed over all rounding bands
    fixed=sum(pi*(lo if pi>=0 else hi)for pi,(lo,hi)in zip(p,limits))
    h=[p[t//7+W]+(p[t//7] if t%7==6 else 0)for t in range(W*7)]
    g=[0]*len(h);a=[0]*len(h);cee=[0]*len(h)
    for j,(t,_,__)in enumerate(reports):
        if t<len(a):a[t]=p[2*W+j]
    if runoff(mode):
        for j,(t,_,__)in enumerate(other):
            g[t]+=p[2*W+R+j]
            if j:
                for d in range(t-6,t+1):g[d]+=p[2*W+R+N-1+j]
    cuts=cutoffs(mode)
    for j,(t,_)in enumerate(cuts):
        for d in range(min(t,len(cee))):cee[d]+=p[j-len(cuts)]
    # Support is affine except for a maximum of a few lines per transferred advance.
    frms=[]
    for (o,f,r,fr,b,m),ids in bundles('coupon',mode):
        mass=bundle_mass(ids)
        x=y=0;options=[]
        for t in range(o,f):
            if fr==2:x+=g[t]
            else:
                x+=a[t]+cee[t]*r
                if fr and t>=receivership:
                    x+=g[t]
                    y+=cee[t]
                else:x+=h[t]
            if business(t+1):options.append((x,y))
        if fr==1 and f>receivership:
            frms.append((mass,options))
        else:
            fixed-=mass*max(options)[0]
    assert len(frms)==2
    def gap(spread):
        q=Fraction(spread)
        top,bot=q.numerator,q.denominator
        score=bot*fixed-sum(mass*max(x*bot+y*top for x,y in opt)for mass,opt in frms)
        return Fraction(score, bot*eps*10**8)
    gap.slope=-sum(mass*max(y for x,y in options)for mass,options in frms)
    return gap
