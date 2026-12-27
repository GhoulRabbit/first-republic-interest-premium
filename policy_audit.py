"""A direct re-evaluation of the two decision bounds.

This implementation reads the face choices and lower test amounts from
the CSV. It rebuilds every possible hinge as a positive-part sum in units
of 1/60 cent. It checks the staged optimization by dynamic programming
on a separate test grid. The proof of the continuous claim is analytic.
"""
from collections import Counter
from fractions import Fraction as F
from funding import read_case
from funding_audit import c, t0, end, jun, read, path, pay, trial, best, check, dt, bp
if not __debug__:raise SystemExit('Enable assertions.')
D=c.D;K=c.K;M=49400*K
def amounts(tag):
    m=read_case(tag)[0]['payments']
    flow={'R':m[-1]}
    for ids,p in zip(c.parts,m):
        _,e,_,r,fr,_=c.loans[ids[0]]
        if e>c.transfer and fr:flow[r]=p
    return {j:tuple(12*sum(v for d,v in flow[i]if d+dt>j)
                       for i in ('R',466,439))for j in range(t0,end)}
observed={c.day(d):(int(x),int(y))for d,x,y in c.rows('line')}
def tests(g,t,amount):
    # For each day or weekly block, alternatives consist of vectors
    # of already truncated lower balances. Store each vector sparsely.
    candidates={0,amount}; terms=[]
    def add(values,w):
        for v in values:candidates.update(v)
        terms.append((w,values))
    for j in range(t,end):
        if jun<=j<end-1:continue
        a,b,f=[p*5 for p in g[j]]
        for v,w in zip((a,a+b,a+b+f),(bp(j)-566,27,539)):
            add([Counter([min(v,amount)])],w)
    for j in range(jun+5,end-1,7):
        if j<t:continue
        lower=(2*observed[j][0]-1)*K*30
        upper=(2*observed[j-7][0]+1)*K*30
        n=j-max(t,jun,j-6)
        s=(2*observed[j][1]-1)*K*210-(6-n)*upper-lower-60*K
        for num,w in zip((1228900,1148515,1091285),(bp(j)-566,27,539)):
            correction=num*K*6
            limit=lower-correction
            add([Counter([min(limit,amount)])],w)
            if n==0:continue
            u=upper-correction
            whole=max(n*limit,s-correction*n)
            opts=[]
            for r in range(n+1):
                if r and u<amount:continue
                a=[amount]*r
                if r<n:
                    m=n-r
                    z=max(limit,(whole-r*u)//m)
                    if z>amount:continue
                    a+=[z]*m
                opts.append(Counter(a))
            assert opts
            add(opts,w)
    assert sum(sum(opts[0].values())for w,opts in terms)==3*(end-t)
    bestloss=-1
    for y in candidates:
        off=sum(w*min(sum(max(0,x-y)*n for x,n in opt.items())for opt in opts)for w,opts in terms)
        v=((end-t)*111125*(amount-y)-247*off)
        bestloss=max(bestloss,v)
    return F(bestloss,247*60*D*K)
def stage(g):
    # Net values if we enlarge the issue by an integral billion on
    # any business date. The last date is common to all tranches.
    q=[i*988*12*K for i in range(51)]
    optimum=[0]*len(q)
    fixed=[0]*len(q)
    for t in reversed(range(t0,end)):
        for i,v in enumerate(q):
            add=247*pay(g[t],t,v)-111125*v
            optimum[i]+=add;fixed[i]+=add
        if c.transact(t):
            for i in reversed(range(len(q)-1)):
                optimum[i]=max(optimum[i],optimum[i+1])
            assert optimum[0]==max(fixed)
def main():
    lo,up=path()
    E,T=amounts('envelope'),amounts('ceiling')
    stage(E);stage(T)
    A=best(E);B=best(T);C=best(up)
    rows=read('regret');worst=0
    assert sorted(A)==[c.day(q['date'])for q in rows]
    for r in rows:
        t=c.day(r['date'])
        low,high=12*int(r['lower_test_cents']),12*int(r['upper_test_cents'])
        assert B[t][1]==C[t][1]==12*M and A[t][1]<=low<high
        bound=min(B[t][0]-trial(T,high)[t],A[t][0]-trial(E,low)[t])
        check(r['lower_m'],bound)
        face=int(r['chosen_face_USD']);assert face%5==0 and 0<=face<=50_000_000_000
        q=face//5*494
        upper1=tests(lo,t,q*60)
        upper2=C[t][0]-trial(up,12*q)[t]
        check(r['excess_upper_m'],upper1)
        check(r['short_upper_m'],upper2)
        w=max(upper1,upper2)
        check(r['upper_m'],w)
        worst=max(worst,w-bound)
    assert worst<F('.872')
    print('Direct uniform comparison for 94 dates. Largest gap',format(worst,'.8f'))
    print('Staged issues on 51 grid points for both schedules agree with the single-size optimum.')
if __name__=='__main__':main()
