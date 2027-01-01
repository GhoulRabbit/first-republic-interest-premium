"""Sequential refinancing. All money/rate comparisons use integers or exact fractions.
Here A is maximum remaining service, m is minimum current service while alive.
A rate of one basis point for one day is 247 ticks at the reference usability.
"""
from bisect import bisect_right
from fractions import Fraction as F
from dataclasses import dataclass

def hull(lines):
    """Upper envelope of a - b*x, 0 <= x <= 1. Keep only positive-length cells."""
    out=[]
    for b,a in sorted(lines,reverse=True):
        if out and b==out[-1][1]:continue
        while out:
            start,b0,a0=out[-1]
            cross=F(a0-a,b0-b)
            if cross>start:break
            out.pop()
        start=cross if out else F(0)
        if start<1:out.append((start,b,a))
    assert out and out[0][0]==0
    return tuple(out)

zero=hull([(0,F(0))])
def value(h,x):
    _,b,a=h[bisect_right(h,x,key=lambda j:j[0])-1]
    return a-b*x

@dataclass
class Step:
    A: int
    floor: int
    costs: range
    discount: int
    later: tuple
    reserve: tuple
    actions: dict

def solve(A,m,costs,d,later,check=False):
    """Solve one date. d is the permitted excess of regret over downside."""
    assert 0<=m<=A and d>=0 and costs.step>0 and costs.start>=0
    wait=hull([(b+m,a) for _,b,a in later]+[(0,F(0))])
    # The left endpoints of G(y)+A*y are sorted. Intersect each accepted
    # quote with exactly one segment to obtain its draw threshold.
    bends=[a+(A-b)*x for x,b,a in wait]
    assert all(x<y for x,y in zip(bends,bends[1:]))
    lines=[(b,a)for _,b,a in wait]
    actions={}
    for c in costs:
        g=A-c-d
        if g<=bends[0]:break
        j=bisect_right(bends,g)-1
        t,b,a=wait[j]
        assert b<A and b<=c
        y=F(g-a,A-b)
        assert t<=y<=1 and (j+1==len(wait)or y<wait[j+1][0])
        price=g-(A-c)*y
        actions[c]=y
        lines.append((c,price))
        if check:
            assert value(wait,y)==g-A*y
            assert price==c*y+value(wait,y)
    h=hull(lines)
    if check:
        for (x,b,a),r in zip(h,[w[0]for w in h[1:]]+[F(1)]):
            if b:assert b<=A*(1-r)-(a-b*r)-d
            assert 0<=a-b*r<=a-b*x
            assert value(h,r)==a-b*r
    return Step(A,m,costs,d,later,h,actions)

def game(days,cap=700,minimum=500,min_quote=300,extra=0,interval=1,
         usable=247,denom=250,check=False):
    """Building blocks for a finite full quote grid and any nonnegative larger rate.
    Units are usable * interval ticks per bp-day. interval=2 permits half-bp offers.
    extra is an annuity difference in bp-days per usable dollar.
    """
    assert len(days)>0 and min(days)>0 and 0<usable<=denom and 0<=minimum<cap
    h=zero;total=0;rev=[]
    for n in reversed(days):
        total+=n
        A=total*cap*usable*interval
        m=n*minimum*usable*interval
        c=range(min_quote*interval*denom*total,A+1,denom*total)
        step=solve(A,m,c,extra*usable*interval,h,check)
        rev.append(step)
        h=step.reserve
    return list(reversed(rev))

def follow(steps,quotes,denom=250,interval=1):
    """Inputs are quotes in face basis points, or None. Output cumulative fractions."""
    q=F(0);out=[]
    for i,(hs,p)in enumerate(zip(steps,quotes,strict=True)):
        if p is not None:
            c=p*interval*hs.costs.step
            assert c in hs.costs or c>hs.A
            q=max(q,hs.actions.get(c,F(0)))
        out.append(q)
    return out

def single(steps,check=False):
    """Exact minimax frontier when at most one placement can be made.
    Constant daily upper service and price floor, as in game(). No future
    draw after issuing: at the next step the cheapest offer is the
    binding rival when any future offer matters. Check via full envelopes.
    """
    p=F(0);out=[];locked=zero
    for i in reversed(range(len(steps))):
        s=steps[i];A=s.A;d=s.discount
        m=s.floor
        H=hull([(b+m,a) for _,b,a in locked]+[(0,F(0))])
        if i+1<len(steps):
            n=steps[i+1]
            assert n.discount==d and n.costs.start*A==s.costs.start*n.A
            B=n.A+m
            f=n.A-n.costs.start-d
        else:f=0;B=0
        assert B<A
        assert H==hull([(B,f),(0,F(0))])
        if check:
            assert value(H,F(0))==max(0,f)
        val=p;record=None;plan={}
        for c in s.costs:
            g=A-c-d
            if g<=p:break
            wait=g
            cand={F(0),F(1),F(g,A)}
            if f>0:cand.update([F(f,B),F(g-f,A-B)])
            issue,y=min((c*x+max(0,g-A*x,f-B*x),x) for x in cand if 0<=x<=1)
            if check:
                W=hull([(A,g)]+[(b,a) for _,b,a in H])
                assert issue==min(c*x+value(W,x) for x in [w[0] for w in W]+[1])
            if issue<wait:plan[c]=y
            need=min(wait,issue)
            if need>val:val=need;record=(i,c,y,issue,wait)
        p=val
        out.append((p,record,plan))
        locked=hull([(A,A-s.costs.start-d)]+[(b,a)for _,b,a in H])
    return list(reversed(out))
