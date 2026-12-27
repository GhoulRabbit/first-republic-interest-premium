"""Check quarterly and district maturity columns directly against repayments.

The original due date determines an ordinary row's bucket.  Transferred
program credits and S,V use the first bucket.  By default, R uses the within-15-day
bucket on June 30 as a feasible assignment, discussed in the text.
"""
from benchmark import *
from collections import Counter
district=[int(c) for c, in rows('district')]
assert len(district)==len(loans) and set(district)==set(range(1,13))
quarters=[list(map(int,r)) for r in rows('quarter_maturity')]
years=[list(map(int,r)) for r in rows('annual_maturity')]
assert [r[0] for r in quarters]==[1,2,3]
assert [r[0] for r in years]==list(range(1,14))
due={(book,int(j)):index(iso) for book,j,iso in rows('maturity')}
assert len(due)==len(universe)
def column(a,t):
    if not a.o<=t<a.f or (a.fr and t>=receivership):return -1
    n=a.m-t
    assert n>0
    return (n>15)+(n>90)+(n>365)
def groups():
    """The order used in the ledgers.  The extra key only splits ten pools."""
    for _,ids in bundles('witness'):
        parts=defaultdict(list)
        for i in ids:
            parts[district[i],tuple(column(loans[i],t) for t in dates)].append(i)
        for key in sorted(parts):yield tuple(parts[key])
def close(x,y):
    assert 2*abs(x-y*K)<=K,(x,y)
def program_row(a,i,pay,b):
    for q,t in enumerate(dates):
        w=column(a,t)
        if w<0:continue
        z=sum(v for d,v in pay.items() if d>t)
        b[q,13,w]+=z
        if q==3:
            assert w<3
            b[q,i,w]+=z
def check_maturities(b,cashfile,h,near='R'):
    # The funding experiment tests other entire-row assignments in June.
    assert near in ('R','S','SR')
    disc=Counter()
    sub={int(j):v for j,v in json.loads(cashfile.read_bytes()).items()}
    for j,a in enumerate(ordinary):
        mat=due[a.book,a.row]
        assert mat>=a.f
        for q,t in enumerate([*dates,begin]):
            if a.t<=t<a.f:
                assert 0<mat-t<=90
                z=int(mat-t>15)
                moves=sub.get(j,[[min(a.f,stop),a.v]])
                val=sum(v for d,v in moves if d>t)
                disc[q,13,z]+=val
                if q>=3:disc[q,a.district,z]+=val
    disc[1,13,0]+=sum(h[c][dates[1]] for c in near)
    for k,x in enumerate(quarters):
        close(h['F'][dates[k]],(0,13761,11276)[k])
        close(sum(h[c][dates[k]] for c in 'SVR' if k!=1 or c not in near),(180100,109128,70608)[k])
        for z,num in enumerate(x[1:3]):close(disc[k,13,z],num)
        for z,num in enumerate(x[3:]):close(b[k,13,z],num)
    for i,*x in years:
        for z in range(2):
            close(disc[4,i,z],x[z])
            close(disc[3,i,z],x[z+2])
        for z,num in enumerate(x[4:]):close(b[3,i,z],num)
