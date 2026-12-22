"""First-quarter identification by a change-of-rate identity.

Amounts in millions of dollars unless indicated otherwise. Work in
million-dollar basis-point days until the last division. Numerical
reports can be cross-checked with statements.py.
"""
from ordinary import *
from fractions import Fraction as F

def march():
    h=F(1,2)
    endq=index('2023-03-31')
    assert endq-begin==90 and endq==22 and day(endq).weekday()==4
    base=500
    assert wr[endq-1]==dict(P=500,Q=550,S=480)
    # Replace the December 31 -- March 30 exposure by 90 daily closings
    # through March 31, minus March 31 and plus December 31.
    center=base*(90*65250-250446+5276)
    error=base*92*h
    for d in range(start+6,21,7):
        for code in wc+'O':
            r=wr[d]['P' if code=='O' else code]-base
            if code=='O':
                if d<6:continue
                m=stamps[d][1]
            else:m=wks[d,code][1]
            center+=7*m*r
            error+=7*abs(r)*h
    # The Thursday-Wednesday calculation includes two December closings
    # too many. The first week's nonnegative class sums bound their effect.
    assert wr[start]==dict(P=450,Q=500,S=440)
    edge=sum(7*(base-wr[start][c])*(wks[start+6,c][1]+h) for c in wc)
    # March 30 is the only accrual date outside these complete weeks.
    Q,S=[7*(wks[27,c][1]+h) for c in 'QS']
    low=center-error-20*S
    high=center+error+edge+50*Q
    # Monotone bridge runoff and announced closing balances. Through
    # March 29 at most half a million is missing on each of 11 dates.
    # On March 30 the April 5 Wednesday closing is a lower bound.
    assert stamps[20][0]==180100 and stamps[27][0]==174609
    missing=11*h+(180100-174609+h)
    out={}
    for t in ('SS','MS','SM','MM'):
        levy=100*(53600*(12-(t[0]=='M'))+126500*(5-(t[1]=='M')))
        a=low+levy-100*missing
        b=high+levy
        out[t]=(a/3650000,b/3650000)
    assert [t for t,(a,b) in out.items() if a<=778+h and b>=778-h]==['SM']
    return center,error,edge,out
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    c,e,z,answers=march()
    print('center, half-width and first-week allowance:',c,e,z)
    for k,(a,b) in answers.items():print(k,*(f'{float(x):.7f}' for x in (a,b)))
