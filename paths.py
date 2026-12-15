"""Inputs, contractual calendar, measurement bands and pricing experiments."""
from pathlib import Path
from datetime import date,timedelta
from collections import Counter,defaultdict
from typing import NamedTuple
from bisect import bisect_left
import csv
START=date(2023,3,9)
def index(s): return (date.fromisoformat(s)-START).days
def day(t):return START+timedelta(days=int(t))
def rows(p):
    with open('data/'+p+'.csv',newline='',encoding='utf-8')as f:
        r=csv.reader(f)
        next(r)
        yield from r

class Loan(NamedTuple):
    o:int
    m:int
    f:int
    b:int
    fr:int
    v:int
    r:int
    c:int
loans=[Loan(index(o),index(m),index(f),int(b),int(fr),int(v),int(r),int(c))
       for j,o,m,f,b,fr,v,r,c in rows('loans')]
assert len(loans)==9812
receivership=index('2023-05-01')
settled=index('2023-11-30')
deadline=index('2024-03-11')
floor=index('2024-01-25')
HOLIDAYS=set(map(index,('2023-05-29 2023-06-19 2023-07-04 2023-09-04 '
  '2023-10-09 2023-11-23 2023-12-25 2024-01-01 2024-01-15 2024-02-19 '
  '2024-05-27 2024-06-19 2024-07-04 2024-09-02 2024-10-14 2024-11-11 '
  '2024-11-28 2024-12-25 2025-01-01 2025-01-20 2025-02-17').split()))
def business(t):return (t+3)%7<5 and t not in HOLIDAYS
week=[(index(t),int(a),int(b))for t,a,b in rows('h41')]
reports=[(index(t),int(a),int(b))for t,a,c,b,*_ in rows('reports')]
W=len(week)
R=len(reports)
assert W==105 and R==26
assert [t for t,a,b in week]==list(range(6,7*W,7))
assert all(business(a.o) and business(a.f) and 0<a.o<a.f<=7*W-1 for a in loans)
other=[(index(t),int(b),int(y))for t,b,y in rows('other')]
O,N=other[0][0],len(other)
# Dummy mass for the non-BTFP loans on the Other credit extensions line.
# An initial discharge on May 3 leaves exactly their unknown closing balance.
pool=228218*10**8
assert N==31 and other[-1][0]==settled-1
def runoff(mode):return mode.startswith('run')
def bundle_mass(ids):return sum(loans[i].v for i in ids)if ids else pool
def bundles(policy,mode='full'):
    groups=defaultdict(list)
    for i,a in enumerate(loans):
        groups[a.o,a.f,a.r,a.fr,0,0].append(i)
    if runoff(mode):groups[O-1,settled,0,2,0,0]=[]
    return list(groups.items())

def price(key,policy,anyday=False):
    """Yield (repayment day, accrued bp-days, repricing events) in date order."""
    o,f,r,fr,b,m=key
    if fr==2:
        for t in range(o+1,f+1):
            if anyday or business(t):yield t,0,0
        return
    assert policy in ('base','coupon','premium','FRtotal','witness')
    for t in range(o+1,f+1):
        if anyday or business(t):
            kept=max(0,t-receivership)*fr
            charge={'base':r*(t-o),'coupon':r*(t-o)+100*kept,
                    'premium':100*kept,'FRtotal':(r+100)*kept,'witness':0}
            yield t,charge[policy],0

def ranges(mode):
    # All lower and upper measurement bands in cents (interest in cent-bp-days).
    def band(center,half):return max(0,center-half),center+half
    lv=[band(v*10**8,5*10**7) for _,v,m in week]
    av=[band(7*v*10**8,35*10**7) for _,m,v in week]
    mo=[band(v*100,50000)for _,v,m in reports]
    assert mode in ('rounded','runrounded','full')
    extra=[band(z*100*3650000,50000*3650000) for t,z in cutoffs(mode)]
    if mode in ('rounded','runrounded'):
        extra=[(max(0,l-h),u+h)for (l,u),h in zip(extra,rounding_bands())]
    if runoff(mode):
        mo.extend(band(v*10**8,5*10**7)for t,v,a in other)
        mo.extend(band(7*a*10**8,35*10**7)for t,v,a in other[1:])
    return lv+av+mo+extra
def flags(mode):
    return False,True

def cutoffs(mode):
    if mode in ('rounded','runrounded'):return [(t,z) for t,_,z in reports]
    return []

def rounding_bands():
    return [sum(max(0,min(t,a.f)-a.o) for a in loans)*1825000 for t,u,z in reports]
