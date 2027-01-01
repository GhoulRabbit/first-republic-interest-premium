"""Policy construction, historical replay, and price and information controls.
Dollar values in millions. All comparisons are exact before display rounding.
"""
from fractions import Fraction as F
from funding import (D,K,read,day,start,stop,plausible,face,eta,rate,
                     orig,actual,balances,read_case,cheap_lower)
from funding_verify import save
from staged import priced
from itertools import product
from pathlib import Path
from adversary import certificate
import sequential as s
import sys
if not __debug__:raise SystemExit('Enable assertions.')
ds=[v-u for u,v in zip(plausible,(*plausible[1:],stop))]
lag=[*read('first_par'),*read('par')[:-2]]
assert [t for t,b in lag]==[str(day(t))for t in (start-1,*plausible[:-1])]
base=[int(b)for t,b in lag]
upper=actual(balances(read_case('envelope')[0]))
lower=orig()
relax=cheap_lower()
Q=face*eta
assert Q==49400*K
def gain(path,orders):
    cash=cost=gross=0
    for d in range(start,stop):
        if d in orders:
            size,p=orders[d]
            assert size>=0
            cost+=(stop-d)*p*size
            cash+=eta*size
        assert 0<=cash<=Q
        x,y,z=path[d]
        gross+=(rate(d)-566)*min(cash,x)+27*min(cash,y)+539*min(cash,z)
    return F(gross-cost,D*K)
def replay(steps,spread,single=None,tick=1):
    quotes=[b+spread for b in base]
    xs=s.follow(steps,quotes,interval=tick)
    records=[(t,u-w,p)for t,u,w,p in zip(plausible,xs,[0]+xs,quotes)if u>w]
    assert all(t<=start+3 for t,_,_ in records)
    assert all(lower[t-1][2]>=Q and upper[t-1][2]>=Q
               for t,_,_ in records if t!=start)
    full={t:(w*face,p)for t,w,p in records}
    def rounded(orders):
        prev=total=0;result={}
        for t,(v,p)in orders.items():
            total+=v
            new=round(total/500)*500
            assert 0<=new<=face
            result[t]=(new-prev,p)
            prev=new
        return result
    exact=gain(lower,full);wit=gain(upper,full)
    neat=rounded(full)
    assert abs(gain(lower,neat)-exact)<F(1,10**6)
    assert abs(gain(upper,neat)-wit)<F(1,10**6)
    # Minimum of a concave gain over a box containing all orders.
    # The opening balance is at least the previous closing floor.
    candidates=[]
    for t,w,p in records:
        bot=Q if t==start else min(Q,relax[t-1][2])
        candidates.append([(t,(w*v/eta,p))for v in sorted({bot,Q})])
    outside=min(gain(relax,dict(combo))for combo in product(*candidates))
    assert outside<=exact<=wit
    total=sum(w for w,p in full.values())
    if single is None:return total/K,exact,wit,outside
    clock=dict(zip(plausible,quotes,strict=True))
    high=priced(upper,clock)[start][0]
    low=priced(lower,clock)[start][1]
    assert exact<=low<=high and wit<=high
    assert max(abs(v*eta)for v,p in full.values())<=Q
    sole={}
    for t,p,(P,_,policy),g in zip(plausible,quotes,single,steps):
        y=policy.get(p*g.costs.step,0)
        if y:
            assert t==start
            sole[t]=(face*y,p)
            break
    pmin=gain(lower,sole);pmax=gain(upper,sole)
    assert pmin<=pmax<=high
    orders=[[spread,str(day(t)),p,w/K,neat[t][0]//100]for t,(w,p)in full.items()]
    return [spread,total/K,exact,wit,outside,low,high,sum(w for w,p in sole.values())/K,pmin,pmax],orders
def caps(n,h,d):
    """Normalized optimum on n simultaneous offers and its dense limit.
    The exponential is enclosed by a pair of adjacent alternating sums.
    """
    if d>=h:return F(0),F(0),F(0),F(0)
    p=min(h,(n+d)/(n+1))
    bn=p*(1-(p-d)/n)**n-d
    fixed=(1-d)*(h-d)/(1+h-d)
    x=h-d;s0=t=F(1)
    for k in range(1,29):
        t*=(-x)/k;s0+=t
    return bn,fixed,h*(s0-t)-d,h*s0-d
def report():
    out=[];order=[];sweep=[]
    cases=[(300,700,500,e,1)for e in [0,5000,10000,20000,30000,40000]]
    cases+=[(250,700,500,0,1),(300,700,0,0,1),(300,650,539,0,1),
            (200,800,400,0,1),(300,700,500,0,2)]
    for num,(lo,top,m,e,step) in enumerate(cases):
        g=s.game(ds,top,m,lo,e,step,check=True)
        single=s.single(g,check=True)
        v=F(49400,D);bp=247*step
        risk=v*s.value(g[0].reserve,0)/bp
        only=v*single[0][0]/bp
        assert risk<=only
        extra=e*v
        V=top*sum(ds)
        h=1-F(lo,top)/eta
        d=F(e,V)
        bn,bone,linf,uinfty=caps(len(ds),h,d)
        assert risk<=bn*v*V<=uinfty*v*V and only<=bone*v*V
        assert abs(uinfty-linf)*v*V<F(1,10**18)
        if num==0:
            certificate(g)
            print('Single worst initial rate',single[0][1][1]//g[0].costs.step)
            for spread in(0,25,50):
                row,trades=replay(g,spread,single)
                out.append(row);order+=trades
                print('Spread',spread,*[format(F(x),'.5f')for x in row[1:]],flush=True)
        face0,win,wit,free=replay(g,0,tick=step)
        sweep.append([lo,top,m,step,e,risk,risk+extra,only,only+extra,only-risk,
                      face0,win,wit,free,linf*v*V,uinfty*v*V,bone*v*V])
        print('Stress',lo,top,m,step,e,*[format(x,'.4f')for x in
              [risk,risk+extra,only,only-risk,win,free,linf*v*V,bone*v*V]],flush=True)
    save('causal','spread_bp face lower_R witness_R lower_all forecast_low_R forecast_high_R one_face one_lower_R one_witness_R',out)
    save('causal_orders','spread_bp date rate_bp face_million rounded_face_dollars',order)
    save('causal_bounds','price_floor cap min_service ticks_per_bp extra_bpdays downside regret one_downside one_regret value_of_return face lower_R witness_R lower_all dense_low dense_high dense_single',sweep)
if __name__=='__main__':report()
