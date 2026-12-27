"""Minimum widths after dated, truthful borrower-specific releases.
The example is a synthetic ledger with identical public accounts.
"""
from funding import read_case, K, D, start, stop, balances, actual, plausible, day
from funding_verify import save
from fractions import Fraction as Q
from itertools import combinations
from collections import Counter
import sys
if not __debug__:raise SystemExit('Enable assertions.')
def setup():
    raw=read_case('interior')[0]
    pair=[Counter(dict(p))for p in raw['payments'][-2:]]
    cap=pair[0]+pair[1]
    cap[stop]-=1
    assert all(v>=0 for v in cap.values())
    dates=[start-1,*plausible,stop]
    cash={d:sum(cap[t] for t in range(start,d+1))for d in range(start-1,stop+1)}
    x=balances(raw)
    r={**{d:x['R'][d]-1 for d in range(start-1,stop)},stop:0}
    assert all(r[d]==r[start-1]-(r[start-1]*cash[d]//cash[stop])for d in r)
    return dates,cash,x,r
def partial(t,r,x,q):
    # Direct allocation, in cents times basis points. Restore R's last cent.
    rem=q
    earned=0
    for price,amount in ((600+25*(t>=56)+25*(t>=140),r+1),
                         (566,x[466][t]),(539,x[439][t])):
        used=min(rem,amount);rem-=used;earned+=used*price
    return earned
def intervals(ds,cash,x,r):
    edges={}
    early,late=[balances(read_case(k)[0])['R'] for k in ('early_R','late_R')]
    for s,e in combinations(ds,2):
        vals=[0]*4
        for t in range(s+1,e):
            lo=max(r[e],r[s]-(cash[t]-cash[s]))
            hi=min(r[s],r[e]+cash[e]-cash[t])
            assert lo<=r[t]<=hi
            if s==start-1 and e==stop:
                assert early[t]==lo+1 and late[t]==hi+1
            for j,q in enumerate([50000*K,49400*K]):
                vals[2*j]+=partial(t,lo,x,q)
                vals[2*j+1]+=partial(t,hi,x,q)
        edges[s,e]=vals
    return edges
def solve(ds,edges,kmax,j):
    cost={(s,e):w[2*j+1]-w[2*j]for (s,e),w in edges.items()}
    out=[]
    previous={ds[0]:(0,())}
    for k in range(kmax+1):
        current={}
        for e in ds[k+1:]:
            current[e]=min((v+cost[s,e],p+(e,))for s,(v,p)in previous.items()if s<e)
        previous=current
        width,p=previous[ds[-1]]
        assert sum(cost[a,b]for a,b in zip((ds[0],*p[:-1]),p))==width
        if k<=2:
            assert width==min(sum(cost[a,b]for a,b in zip((ds[0],*c),(*c,ds[-1])))
                              for c in combinations(ds[1:-1],k))
        assert not out or width<=out[-1][1]
        out.append((k,width,p[:-1]))
    return out
def run():
    ds,cash,x,r=setup();edges=intervals(ds,cash,x,r)
    results=[]
    for j,label in enumerate(['universal','calibrated']):
        out=solve(ds,edges,len(ds)-2,j)
        assert out[-1][1]==0
        for k,width,p in out:
            dates=' '.join(str(day(t))for t in p)
            v=Q(width,K*D)
            results.append([label,k,v,dates])
            if k in (0,1,2,3,4,6,8,12):print(label,k,format(v,'.8f'),dates)
        print(label,'minimum counts at 100, 50, 10, 1 and 0 million',
              *(min(k for k,u,p in out if u<=t*K*D)for t in [100,50,10,1,0]))
    save('disclosure','criterion count residual_width_USD_m dates',results)
    print('Shortest paths, both terminal schedules and all two-disclosure choices checked.')
if __name__=='__main__':run()
