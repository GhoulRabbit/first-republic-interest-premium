"""Independent finite tests of the ordered-support criterion.

A row is a bit mask on a fixed ordered column set. Covers arbitrary (also
non-interval) supports on 3 or 4 columns, up to row relabeling. For each
support, check every square submatrix with one unit at each vertex.
"""
from itertools import permutations,combinations,combinations_with_replacement
from functools import lru_cache

def violates(rows):
    n=len(rows)
    if n==2:return False
    # Only induced holes, dominoes and K3,3 minus one middle entry matter.
    if any(x.bit_count()<2 for x in rows):return False
    deg=[sum(x>>j&1 for x in rows)for j in range(n)]
    if min(deg)<2:return False
    if max(deg)==2:
        reached=1
        for _ in rows:
            for x in rows:
                if x&reached:reached|=x
        return reached==(1<<n)-1
    if n!=3:return False
    return sum(deg)==7 or (sum(deg)==8 and deg[1]==2)

@lru_cache(None)
def sinks(rows):
    n=len(rows);perm=list(permutations(range(n)))
    matches=[p for p in perm if all(mask>>t&1 for mask,t in zip(rows,p))]
    if not matches:return False,0,0
    bad=False
    for rank in perm:
        count=0
        for p in matches:
            if all((rank[i]-rank[j])*(p[i]-p[j])>0 or
                   not (rows[i]>>p[j]&rows[j]>>p[i]&1)
                   for i,j in combinations(range(n),2)):count+=1
        assert count>0
        if count>1:bad=True
    return bad,len(perm),len(perm)*len(matches)
def squares(rows):
    n=len(rows)
    for k in range(2,n+1):
        for sub in combinations(rows,k):
            for cols in combinations(range(n),k):
                yield tuple(sorted(sum(((x>>j)&1)<<i for i,j in enumerate(cols)) for x in sub))
def test(n):
    num=bad=diag=queries=match=0
    for rows in combinations_with_replacement(range(1,1<<n),n):
        num+=1
        obstructed=disagree=False
        for sub in squares(rows):
            diag+=1
            violation=violates(sub)
            many,q,v=sinks(sub);queries+=q;match+=v
            obstructed|=violation;disagree|=many
        assert obstructed==disagree,rows
        bad+=obstructed
    return num,bad,diag,queries,match
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    for n in (3,4):print(n,*test(n))
