"""Optimal regret against perfect foresight. Integer cents for q.
H(q) = 247 times the net gain in cent-bp-days for eta = 247/250.
"""
from fractions import Fraction as F
from funding import (K,D,read_case,actual,balances,stamps,rate,start,stop,
                     plausible,day,jun,face,eta,weighted_size,value)
from funding_bounds import ceiling_path
from funding_verify import save
import sys
if not __debug__:raise SystemExit('Enable assertions.')
norm=247*D*K
cost=111125
Qmax=49400*K
def groups(t):
    out=[]
    r=4392698117500
    if t<jun:
        for u in range(t,jun):
            for w,x in zip((rate(u)-566,27,539),(r,r+80375*K//10,r+137605*K//10)):
                out.append((w,x,x,1,x))
    for e in range(118,189,7):
        k=e-max(e-6,jun,t)+1
        if k<=0:continue
        lo=stamps[e][0]*K-K//2
        hi=stamps[e-7][0]*K+K//2
        a=max(lo*k,7*(stamps[e][1]*K-K//2)-(7-k)*hi)
        assert lo*k<=a<=hi*k
        for w,v in zip((rate(e)-566,27,539),(137615*K//10,5723*K,0)):
            shift=1091285*K//10+v
            out.append((w,lo-shift,lo-shift,1,lo-shift))
            if k>1:
                rem=max((k-1)*lo,a-lo-K)
                out.append((w,lo-shift,hi-shift,k-1,rem-(k-1)*shift))
    for w,x in zip((84,27,539),(0,55525*K//10,112755*K//10)):
        out.append((w,x,x,1,x))
    assert sum(z[3]for z in out)==3*(stop-t)
    return out
def H(x,t,q):
    z=-cost*(stop-t)*q
    for d in range(t,stop):
        p=x[d]
        z+=247*((rate(d)-566)*min(q,p[0])+27*min(q,p[1])+539*min(q,p[2]))
    return z
def over(g,t,q):
    # In each block, h entries reach q. For the remainder only the
    # lower mean is needed. A common denominator of 60 covers 1,...,6.
    scale=60
    Q=q*scale
    knots={0,Q}
    slopes={}
    full=0
    varying=[]
    for w,L,U,k,total in g:
        assert k<=6 and 0<=L<=U and L*k<=total<=U*k
        if q<=L:
            full+=w*k
        elif q>=U:
            x=scale*total//k
            knots.add(x)
            slopes[x]=slopes.get(x,0)+w*k
        else:
            options=[(k,0)]
            for h in range(k):
                x=max(L*scale,(total-h*U)*scale//(k-h))
                if x<=Q:
                    knots.add(x)
                    options.append((h,x))
            varying.append((w,k,options))
    def evaluate(v):
        cost_diff=(stop-t)*cost*(Q-v)
        cash=full*(Q-v)+sum(n*(x-v)for x,n in slopes.items()if x>v)
        for w,k,opt in varying:
            cash+=w*min(h*(Q-v)+(k-h)*max(0,x-v)for h,x in opt)
        return cost_diff-247*cash
    # The least of the options is concave between successive knots.
    # Therefore the greatest regret bound is at a knot.
    out,v=max((evaluate(v),v)for v in knots)
    return F(out,scale),F(v,scale)
def run():
    E,T=[actual(balances(read_case(k)[0]))for k in ('envelope','ceiling')]
    U=ceiling_path()
    rows=[];worst=(0,0)
    for t in plausible:
        g=groups(t)
        for x in (T,U):
            assert weighted_size(x,t)==face
            assert all(x[d][1]>=Qmax and x[d][2]>=Qmax for d in range(t,stop))
        qE=weighted_size(E,t)*eta
        assert qE==int(qE) and qE<Qmax
        qE=int(qE)
        Emax=H(E,t,qE);Tmax=H(T,t,Qmax);Umax=H(U,t,Qmax)
        assert F(Emax,norm)==value(E,t,F(qE,eta))
        # Find a pair of adjacent five-dollar issues bracketing the
        # crossing of the two witness regrets.
        def adverse(q):return Emax-H(E,t,q)
        def favorable(q):return Tmax-H(T,t,q)
        L=qE//494;R=Qmax//494;assert Qmax%494==0
        while L+1<R:
            j=(L+R)//2
            if adverse(j*494)>=favorable(j*494):R=j
            else:L=j
        lo,hi=L*494,R*494
        assert lo>=qE and favorable(hi)>=0
        lower=min(favorable(hi),adverse(lo))
        def support(q):
            excess,peak=over(g,t,q)
            short=Umax-H(U,t,q)
            return max(excess,short),q,excess,short,peak
        a=support(hi);best=a
        b=support(hi-10**6*494)
        for i in range(4):
            da,db=a[2]-a[3],b[2]-b[3]
            if da==db:break
            q=max(0,min(Qmax,round(F(da*b[1]-db*a[1],494*(da-db)))*494))
            if q==a[1] or q==b[1]:break
            b,a=a,support(q)
            best=min(best,a)
        _,q,excess,short,peak=best
        assert excess>=adverse(q) and short>=favorable(q)
        upper=max(excess,short)
        worst=max(worst,(F(upper-lower,norm),t))
        assert F(lower,norm)>0
        rows.append([day(t),q//494*5,F(lower,norm),F(upper,norm),
                     F(excess,norm),F(short,norm),F(peak,K),lo,hi])
        if t in [54,88,116,118,145,176,189]:
            print(day(t),q//494*5,*[format(F(x,norm),'.8f') for x in [lower,upper,excess,short]],flush=True)
    assert worst[0]<F('.872') and str(day(worst[1]))=='2023-06-06'
    assert rows[0][1]==46212399290 and rows[0][2]>F('19.2131') and rows[0][3]<F('19.7061')
    from funding import orig
    assert value(orig(),start,rows[0][1]*100)>F('157.95')
    print('Largest difference',day(worst[1]),format(worst[0],'.8f'))
    save('regret','date chosen_face_USD lower_m upper_m excess_upper_m short_upper_m peak_cash_m lower_test_cents upper_test_cents',rows)
if __name__=='__main__':run()
