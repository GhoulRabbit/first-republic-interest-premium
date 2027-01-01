"""Produce and independently read a single-path lower certificate.
One row per prefix. At a quote, the challenger may stop quoting
and keep the loans alive at the high rate, or take the low continuation.
"""
from fractions import Fraction as F
from pathlib import Path
from bisect import bisect_right
from funding import plausible,day,stop,D
import csv,io,sys

def spine(steps):
    import sequential as s
    rows=[];b=steps[0].reserve[0][1];a=s.value(steps[0].reserve,0)
    for i,w in enumerate(steps):
        if a==0:break
        H=s.hull([(q+w.floor,p)for _,q,p in w.later]+[(0,F(0))])
        if any((q,p)==(b,a)for _,q,p in H):
            rate='closed';q=b;p=a
        else:
            rate=b//w.costs.step
            assert b==rate*w.costs.step
            y=w.actions[b]
            _,q,p=H[bisect_right(H,y,key=lambda z:z[0])-1]
            assert w.A>q and q<=b
            assert a==F((b-q)*(w.A-b-w.discount)+(w.A-b)*p,w.A-q)
        rows.append([str(day(plausible[i])),rate])
        b,a=(q-w.floor,p) if p else (0,0)
    assert a==b==0
    return rows

def verify(rows):
    """Use only the two-column adversary file, calendar and base parameters.
    All units here are bp-days per dollar. No thresholds, hulls or DP.
    """
    a=b=F(0)
    assert 1<=len(rows)<=len(plausible)
    for i in reversed(range(len(rows))):
        date,rate=rows[i];t=plausible[i]
        assert date==str(day(t))
        if a:b+=500*((*plausible,stop)[i+1]-t)
        if rate=='closed':continue
        assert int(rate)>=300
        V=700*(stop-t)
        c=F(250*int(rate)*(stop-t),247)
        assert b<=c<V
        mix=(c-b)/(V-b)
        assert mix*V+(1-mix)*b==c
        a,b=mix*(V-c)+(1-mix)*a,c
    assert 38908280 < a*49400*10**5/D < 38908281
    return a

def certificate(steps):
    data=io.StringIO()
    csv.writer(data,lineterminator='\n').writerows([['business_date','face_bp'],*spine(steps)])
    target=Path('funding/adversary.csv')
    if '--write' in sys.argv:target.write_bytes(data.getvalue().encode())
    assert data.getvalue().encode()==target.read_bytes()
    rows=list(csv.reader(target.read_text(encoding='utf8').splitlines()))[1:]
    a=verify(rows)
    assert steps[0].reserve[0][2]==a*247
    print('Exact lower certificate:',len(rows),'dates, value',round(float(a*49400/D),8),'million.')
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    with Path('funding/adversary.csv').open(encoding='utf8')as f:
        a=verify(list(csv.reader(f))[1:])
    print('Verified lower bound (million):',float(a*49400/D))
