"""Ordered repayment slots. Only integer arithmetic, no optimization package."""
from collections import Counter
from itertools import combinations, combinations_with_replacement, permutations, product

def obstruction(intervals):
    """An induced domino on three rows and three dates, or None.

    Intervals consist of inclusive, consecutively indexed permitted dates.
    Zero column margins are allowed. The obstruction concerns all margins.
    """
    for i,(a,b) in enumerate(intervals):
        for j,(c,d) in enumerate(intervals):
            if a<c<=b<d:
                for k,(e,f) in enumerate(intervals):
                    if e<c and f>b:
                        return (i,j,k),(c-1,c,b+1)

def assign(intervals,mass,capacity,rank):
    """rank[i] is the rank of the weight of row i, from low to high.

    On a domino-free pattern this maximizes every separable linear
    objective with this row order and any increasing date score. The
    routine also checks feasibility. The caller tests the pattern once.
    """
    q=list(capacity); b=list(mass); n=len(b); m=len(q)
    assert len(intervals)==n and sorted(rank)==list(range(n))
    assert all(0<=l<=h<m for l,h in intervals)
    assert all(type(x)==int and x>=0 for x in q+b) and sum(q)==sum(b)
    result=[{} for _ in b]
    for x in range(m):
        while q[x]:
            # Each prefix must fit the remaining mass expiring in it.
            due=[0]*m
            for i,(_,h) in enumerate(intervals):
                if b[i] and h<x:raise ValueError('Missed deadline')
                due[h]+=b[i]
            s=0; slack=[]
            for h in range(x,m):
                s+=q[h]-due[h]
                if s<0:raise ValueError('Overfull prefix')
                if s==0:break
                slack.append(s)
            else:raise ValueError('Unbalanced instance')
            candidates=[i for i,(l,r) in enumerate(intervals) if b[i] and l<=x<=r<=h]
            if not candidates:raise ValueError('Unfillable slot')
            i=min(candidates,key=rank.__getitem__)
            z=min([q[x],b[i]]+slack[:intervals[i][1]-x])
            assert z>0
            result[i][x]=result[i].get(x,0)+z
            q[x]-=z; b[i]-=z
    assert not any(b)
    return result

def signature(rows,m):
    """Number of units assigned at or after each noninitial date, by row."""
    return tuple(tuple(sum(z for t,z in row.items() if t>=j) for j in range(1,m)) for row in rows)

def enumerate_plans(intervals,m,units):
    """All transportation tables with the given total, grouped by margins."""
    n=len(intervals)
    allowed=[(i,j) for i,(l,h) in enumerate(intervals) for j in range(l,h+1)]
    plans={}
    for entries in combinations_with_replacement(allowed,units):
        q=[0]*m; b=[0]*n; rows=[Counter() for _ in b]
        for i,t in entries:
            q[t]+=1; b[i]+=1; rows[i][t]+=1
        plans.setdefault((tuple(b),tuple(q)),[]).append(signature(rows,m))
    return plans

def upper_test(vals,order,m):
    # Every top-rank subset and every date suffix. The maxima are
    # independent of the selected candidate, including on a tie.
    for h in range(1,len(order)):
        for t in range(m-1):
            yield sum(vals[i][t] for i in order[h:])

def test_pattern(intervals,m,units):
    """Compare batched greedy with complete enumeration at a small total."""
    n=len(intervals); count=0; checked=0
    obstruction_found=obstruction(intervals)
    failed=False
    for u in units:
        for (b,q),choices in enumerate_plans(intervals,m,u).items():
            count+=1
            # Insert the inactive rows at the start, with arbitrary order.
            # Their rank has no effect on any table.
            active=[i for i in range(n) if b[i]]
            for order in permutations(active):
                rank_order=tuple(i for i in range(n) if not b[i])+order
                rank=[rank_order.index(i) for i in range(n)]
                test=assign(intervals,b,q,rank)
                assert [sum(row.values()) for row in test]==list(b)
                assert [sum(row.get(j,0) for row in test) for j in range(m)]==list(q)
                out=signature(test,m)
                assert out in choices
                checked+=1
                if len(choices)==1:continue
                scores=[tuple(upper_test(c,order,m)) for c in choices]
                maxima=tuple(map(max,zip(*scores)))
                if maxima not in scores:failed=True
                if not obstruction_found:
                    assert tuple(upper_test(out,order,m))==maxima
    assert failed==bool(obstruction_found),(intervals,failed)
    return count,checked

def exhaustive(n,m,units):
    # All nonempty interval types, up to permutations of row labels.
    intervals=list(combinations_with_replacement(range(m),2))
    patterns=bad=cases=tests=0
    for I in combinations_with_replacement(intervals,n):
        patterns+=1
        bad+=int(bool(obstruction(I)))
        a,b=test_pattern(I,m,units)
        cases+=a;tests+=b
    return (patterns,bad,cases,tests)

if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    import sys
    print('patterns, patterns with domino, feasible margins, priority tests')
    print('3x3, total 0..5:',exhaustive(3,3,range(6)),flush=True)
    if '--full' in sys.argv:print('4x4, total 0..4:',exhaustive(4,4,range(5)),flush=True)
