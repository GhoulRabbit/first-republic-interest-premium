"""Separate necessary inequalities for discount-window charge dates."""
from benchmark import *
from fractions import Fraction as F
from march import march
from collections import defaultdict
mm=F(1,2)
def regular_bounds(d,k):
    # Each draw can stay at face until its final date. A draw is still
    # at face before its earliest possible partial repayment.
    a0=a1=0
    for j,a in enumerate(ordinary):
        if a.t<=d<a.f and a.c==k:
            a1+=a.v
            a0+=a.v if d<possible(j)[0] else 1
    return F(a0,K),F(a1,K)
def needed(q=1,detail=False):
    # YTD charge through the day preceding June 30 (or September 30).
    assert q in (1,2)
    t=dates[q]; base=wr[t]['P']+100
    mean=davg[q]; stock=dstock[q]
    cen=base*(mean*(t-begin)+5276-stock)
    err=base*mm*(t-begin+2)
    stopw=t-t%7-1
    assert day(stopw).weekday()==2
    for w in range(start+6,stopw+1,7):
        for k in wc+'O':
            if k=='O':
                if w<6:continue
                m=stamps[w][1]
                r=wr[w]['P']+100
            else:
                m=wks[w,k][1]
                r=wr[w][k]
            cen+=7*(r-base)*m
            err+=7*abs(r-base)*mm
    # Remove the 100 bp credited to every day of O in the calculation
    # above on dates when the bridges are still at the primary rate.
    early=sum(fixed)
    for k,delay in zip('SV',(0,1)):
        o,f,v=window[k]
        assert min(pools[-3+'SV'.index(k)].dates())>=dt[k]+delay
        early+=(dt[k]+delay-o)*v
    cen-=100*F(early,K)
    # Reverse the first two regular-book corrections and add the final
    # one (June 29) or two (September 28 and 29) directly.
    edge=[F(0),F(0)]
    for d in [start,start+1,*range(stopw+1,t)]:
        for k in wc:
            low,high=regular_bounds(d,k)
            a=(wr[d][k]-base)*(-1 if d<begin else 1)
            edge[0]+=min(a*low,a*high)
            edge[1]+=max(a*low,a*high)
    # F is not part of D, but was included with O in the weekly correction.
    # Only dates before the final primary-rate change require a bound.
    assert reports[3][0]==index('2023-05-31')
    h=next(v for d,v,_ in week if d==reports[3][0])
    floor_may=F(reports[3][1]-500,10**6)-h-mm
    face=F(sum(a.mass for a in pools if a.kind=='F'),K)
    prog=[F(0),F(0)]
    for d in range(receivership,t):
        c=base-(wr[d]['P']+100)
        if c==0:continue
        assert c>0
        low=floor_may if d<=reports[3][0] else (bf_acct[1]-mm if d<=dates[1] else bf_acct[2]-mm)
        high=face if d<reports[3][0] else (floor_may+F(1001,1000) if d<dates[1] else bf_acct[1]+mm)
        prog[0]+=low*c;prog[1]+=high*c
    y=[(cen+edge[i]+prog[i]+(2*i-1)*err)/3650000 for i in (0,1)]
    if detail:print('constant',cen,'error',err,'edges',list(map(float,edge)),'program',list(map(float,prog)))
    return y
def lag_bounds():
    from accounting import first
    return [x/36500 for x in first()]
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    _,_,_,out=march()
    for i in (1,2):
        y=needed(i,True)
        print(i,'May 1',list(map(float,y)),'printed',dinterest[i])
        l,h=lag_bounds()
        print(i,'May 2',float(y[0]-h),float(y[1]-l))
