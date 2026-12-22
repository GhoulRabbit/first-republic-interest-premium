"""Data and linear prices for the expanded receivership experiment."""
from paths import *
from itertools import accumulate
from fractions import Fraction
from functools import lru_cache
K=10**8                       # cents per million dollars
U=365000000                    # cent-basis-point-days per dollar
primary={index(t):int(r) for t,r in rows('primary')}
stamps={index(t): (int(a),int(b)) for t,a,b in rows('line')}
assert stamps.pop(settled+6)==(0,0)
lines=[(t,*stamps[t]) for t in range(6,settled,7)]
assert lines[7:]==other and len(lines)==38
C=len(lines)
assert 7*C==settled==266
dt={c:index(d) for c,d in zip('SVR',('2023-03-19','2023-03-26','2023-05-01'))}
end={c:index(d) for c,d in zip('SVR',('2023-10-10','2023-11-30','2023-09-15'))}
# S = Signature Bridge, V = Silicon Valley Bridge, R = First Republic discount window.
# Only bridge advances other than the three loans of interest enter the fixed line.
fixed=[0]*settled
window={}
for q,n,c,a,m,t,r,v,y,g in rows('discount'):
    o,f=index(a),index(t)
    assert primary[o]==int(r) and int(v)+int(y)==int(g)
    if f==end[c]:
        assert c not in window and int(y)==0
        window[c]=(o,f,int(v))
    elif c=='R':
        assert index(a)<=index('2023-04-28') and f<=receivership
        assert int(y)==60900*K
    else:
        assert business(o) and business(f) and not any(business(d) for d in range(o+1,f))
        for d in range(o,f):fixed[d]+=int(v)
assert window=={'S':(8,215,53600*K),'V':(15,266,126500*K),'R':(43,190,60900*K)}
assert dt=={'S':10,'V':17,'R':53}
# Observation order matches the pricing and replay routines.
J=2*W+R
A=J+2*C
L=A+R
class Pool(NamedTuple):
    kind:str
    first:int
    final:int
    mass:int
    reserve:int
    o:int
    r:int
    def dates(self):
        return (d for d in range(self.first,self.final+1) if business(d))
    def on_line(self):
        return receivership if self.kind in ('R','F') else self.o
    def starts(self):
        return receivership if self.kind=='F' else dt[self.kind]
def design():
    pools=[]
    for (o,f,r,fr,*_),ids in bundles('witness'):
        pools.append(Pool('F' if fr and f>receivership else 'B',o+1,f,bundle_mass(ids),len(ids),o,r))
    for c in 'SVR':
        o,f,v=window[c]
        pools.append(Pool(c,receivership if c=='R' else o+1,f,v,1,o,0))
    return pools
pools=design()
assert len(pools)==3489 and sum(a.kind=='F' for a in pools)==2
def weekobs(close,ds):
    return [close[d] for d,_,_ in ds]+[sum(close[d-6:d+1]) for d,_,_ in ds]
offsets=weekobs(fixed,lines)
@lru_cache(None)
def limits():
    def rng(u,s):return max(u-s,0),u+s
    lo=ranges('rounded')
    line=[rng(K*v,K//2) for t,v,m in lines]+[rng(7*K*m,7*K//2) for t,v,m in lines]
    return lo[:J]+[(l-c,h-c) for (l,h),c in zip(line,offsets)]+lo[J:]
def total_info():
    # Post-transfer charges only. The initial short block below uses face amounts as a reference.
    s,v=dt['S'],dt['V']
    assert day(s).weekday()==day(v).weekday()==6
    held=[(d,53600+126500*(d>=v)) for d in range(s,21)]
    base=sum(x for d,x in held)
    gross=sum(x*(primary[d]+100)for d,x in held)
    for t,w,m in lines[3:]:
        assert all(primary[j]==primary[t]for j in range(t-6,t+1))
        base+=7*m
        gross+=7*m*(primary[t]+100)
    return base,gross
