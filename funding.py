"""Funding experiment: exact daily cash, cap prices and lower paths.

Dates are indices after 9 March 2023, principal in cents, and rates in
basis points (bp). Values returned by value() are million dollars.
An issue size may be continuous in the optimization bounds.
"""
from fractions import Fraction as F
from pathlib import Path
import csv, json
from collections import Counter
from benchmark import (stamps, day, business, index, K, primary, window,
                       dt, end, dates, firstfree, ordinary, loans)
from maturity import groups

D = 3650000
start = index('2023-05-02')
stop = index('2023-09-15')
jun = index('2023-06-30')
sep = index('2023-09-30')
aug = index('2023-08-31')
plausible = tuple(d for d in range(start,stop) if business(d))
assert (start,stop,jun,sep,aug,len(plausible))==(54,190,113,205,175,94)
def read(name):
    with Path('funding',name+'.csv').open(encoding='utf8',newline='') as f:
        r=csv.reader(f);next(r);return list(r)
[params]=read('note')
assert params[:2]==['2023-09-15','2028-05-04']
face=int(params[2])*100
price=F(int(params[3]),1000)
eta=F(int(params[4])*100,face)
assert (face,price,eta)==(50000*K,F(889,2),F(247,250))
expenses={}
for c,(i,t,y,b,v) in zip('SVR',read('receivers'),strict=True):
    assert int(i)==10541+'SVR'.index(c) and int(b)-int(y)==int(v)
    assert index(t)==dt[c]+int(c!='R')
    expenses[c]=F(int(v)+1,10**6)
assert expenses==dict(S=F('1465.186132'),V=F('3042.842224'),R=F('1612.218718'))
ids={a.r:j for j,g in enumerate(groups()) for a in [loans[g[0]]]
     if a.fr and a.f>53 and len(g)==1}
assert set(ids)=={439,466}
two={a.r:a for a in loans if a.fr and a.f>53}
assert len(two)==2 and two[439].v==5723*K
low=two[439].v
total=sum(a.v for a in two.values())
assert total==1384414061978
maxR=window['R'][2]
minF=11275*K+K//2
MID=13761*K+K//2
U=total+maxR
def rate(d):return primary[d]+100

def assign_pair(obj,kind):
    # Reserve R's final cent. Only V can pay after September 15.
    v,r=[Counter(dict(p))for p in obj['payments'][-2:]]
    a,b=[Counter({d:w for d,w in p.items() if d<start})for p in (v,r)]
    b[stop]=1
    spare=v+r-a-b
    available=sum(w for d,w in spare.items()if d<=stop)
    need=sum(r.values())-sum(b.values())
    assert 0<need<available
    passed=assigned=0
    for d in sorted(spare,reverse=(kind=='late')):
        cap=spare[d] if d<=stop else 0
        passed+=cap
        if kind=='interior':
            z=passed*need//available-assigned
        else:z=min(need-assigned,cap)
        assert 0<=z<=cap
        a[d]+=spare[d]-z;b[d]+=z;assigned+=z
    assert assigned==need and a+b==v+r
    obj['payments'][-2:]=[[[d,v]for d,v in sorted(t.items())if v]for t in (a,b)]

def read_case(name):
    pair=name in ('early_R','late_R','interior')
    kind=name.split('_')[0]
    if pair:name='pair'
    if name in ('valley_high','valley_low','may1_100','larger'):
        obj=json.loads(Path('ledgers',name+'.json').read_bytes())
        return obj,'R'
    update=({'base':('valley_low' if name=='ceiling' else 'valley_high'),'near':'R'} if name in ('envelope','ceiling')
            else json.loads(Path('certs',name+'.json').read_bytes()))
    obj=json.loads(Path('ledgers',update['base']+'.json').read_bytes())
    if name not in ('envelope','ceiling'): obj['payments'][-3:]=update['payments']
    if pair:assign_pair(obj,kind)
    if name=='envelope':
        obj['payments'][-1]=compress(obj['payments'][-1])
    if name=='ceiling':
        # Make 380 million available in S on September 14, preserving
        # the sum of the week's balances by a three- and four-day delay.
        m=Counter(dict(obj['payments'][-3]))
        a=380*K
        b=(a-8)//3
        assert 3*b+8==a
        for t,v in ((189,a),(190,-a-b-2),(193,b),(194,2)):m[t]+=v
        obj['payments'][-3]=[[d,v]for d,v in sorted(m.items())if v]
    if name in ('shortfall','envelope','ceiling'):
        # 190 million moved from each of Sep 1 and 27 to Sep 14,
        # with the reverse change in V. All three amounts settle in September.
        for i,sign in [(ids[466],1),(-3 if name=='ceiling' else -2,-1)]:
            m=Counter(dict(obj['payments'][i]))
            for t,x in [(176,-1),(189,2),(202,-1)]:
                m[t]+=sign*190*K*x
                assert m[t]>=0
            obj['payments'][i]=[[d,v]for d,v in sorted(m.items())if v]
    return obj,update['near']

def balances(obj):
    data=dict(zip('SVR',obj['payments'][-3:]))
    data.update({r:obj['payments'][i] for r,i in ids.items()})
    return {c:{d:sum(v for t,v in pay if t>d)
               for d in range(window[c][0] if c in window else two[c].o,
                              window[c][1] if c in window else two[c].f)}
            for c,pay in data.items()}

def bills(x):
    accrual={c:sum(w*(primary[d]+100*(d>=dt[c]+(c!='S')))
                        for d,w in x[c].items()) for c in 'SVR'}
    pre={c:sum(w*(primary[d]+100*(d>=dt[c]+(c!='S'))) for d,w in x[c].items() if d<dt[c]+(c!='R')) for c in 'SVR'}
    for r in (439,466):
        accrual['R']+=sum(w*(r+100*(d>=53)) for d,w in x[r].items())
        pre['R']+=sum(w*r for d,w in x[r].items() if d<53)
    full={c:F(v,K*D) for c,v in accrual.items()}
    post={c:full[c]-F(pre[c],K*D) for c in 'SVR'}
    return full,post

def actual(x):
    return {d:(x['R'][d],x['R'][d]+x[466][d],
                      x['R'][d]+x[466][d]+x[439][d]) for d in range(start,stop)}

def high_week(e):
    """Maximize earlier balances, using equal closes through weekends."""
    u=stamps[e-7][0]*K+K//2
    x,m=stamps[e]
    l=x*K-K//2
    remaining=max(0,7*(m*K-K//2-l))
    ds=[d for d in range(e-6,e+1)if business(d)]+[e+1]
    assert ds[0]==e-6
    z=[]
    for d,h in zip(ds,ds[1:]):
        n=h-d
        use=min(remaining,n*(u-l))
        z.extend([l+F(use,n)]*n)
        remaining-=use
    assert not remaining and z==sorted(z,reverse=True)
    return z

def ordinary_bounds(t):
    pairs=[(a.v if t<firstfree[j] else 1,a.v)
           for j,a in enumerate(ordinary) if a.t<=t<a.f]
    return tuple(sum(k)for k in zip(*pairs))

def orig():
    """Lower envelope for the June assignment used in version 2."""
    r=(157373-109128-1)*K-ordinary_bounds(jun)[1]
    h=r+13760*K+K//2-low
    assert 43926*K<r<43927*K and h>face
    out={d:(r,h,h+low) for d in range(start,jun)}
    for e in range(118,189,7):
        assert day(e).weekday()==2
        for d,c in zip(range(e-6,e+1),high_week(e)):
            if d<jun: continue
            z=c-109128*K-K//2
            assert z>MID
            out[d]=(z-MID,z-low,z)
    out[189]=(0,minF-low,minF)
    assert set(out)==set(range(start,stop))
    return out

def cheap_lower():
    """Assignment-free bounds. C can only decline from May 1 onward."""
    out={}
    for d in range(start,stop):
        e=6+7*(d//7)
        other=stamps[e][0]*K-K//2
        f=(1376050*K//100 if d<=jun else (135383995*K//10000 if d<=144 else
           (132747955*K//10000 if d<=aug else minF)))
        net=max(other-164954*K,f)
        out[d]=(max(0,net-total),net-low,net)
    return out

def exposed(k):
    """Lower path using the single-crossing theorem. A negative first
    component is allowed in this *inequality* only, never as an actual cash flow.
    k is an upper bound for the clipping parameter in cents.
    """
    out={}
    assert 228216*K-k>U
    for d in (54,55):out[d]=(U-total,U-low,U)
    for e in range(62,189,7):
        assert stamps[e][0]*K-K//2-k>minF
        for d,c in zip(range(e-6,e+1),high_week(e)):
            z=min(U,c-k)
            out[d]=(z-total,z-low,z)
    out[189]=(minF-total,minF-low,minF)
    return out
def full_weight(k):
    """Jensen upper bound for the reference path at k, million dollars."""
    m=U*(rate(54)+rate(55))
    for e in range(62,189,7):
        assert all(rate(d)==rate(e) for d in range(e-6,e+1))
        assert stamps[e][0]*K-K//2-k>=minF
        m+=rate(e)*7*min(U,stamps[e][1]*K+K//2-k)
    m+=rate(189)*max(minF,min(U,stamps[188][0]*K+K//2-k))
    return F(m,D*K)

def benefits(path,t,q,a=0):
    return sum((rate(d)-566)*min(q,x)+27*min(q,y)+(539-a)*min(q,z)+a*q
               for d,(x,y,z) in path.items()if d>=t)
def value(path,t,n=face,qratio=eta,a=0,b=price):
    assert 0<=a<=539 and 0<=n<=face
    return F(benefits(path,t,n*qratio,a)-(stop-t)*n*b,D*K)
def curve(path,n=face,qratio=eta,a=0,b=price):
    q=n*qratio
    result={};money=0
    for d in reversed(range(start,stop)):
        x,y,z=path[d]
        money+=(rate(d)-566)*min(q,x)+27*min(q,y)+(539-a)*min(q,z)+a*q-n*b
        if business(d):result[d]=F(money,D*K)
    return result
def weighted_size(path,t,qratio=eta,a=0,b=price):
    """Leftmost optimum in usable cents converted to continuous face cents."""
    weights=Counter()
    for d,(x,y,z) in path.items():
        if d<t:continue
        weights[x]+=rate(d)-566
        weights[y]+=27
        weights[z]+=539-a
    slope=F((stop-t)*(b/qratio-a))
    for x in sorted(weights,reverse=True):
        if x<=0: break
        if weights[x]>slope:return min(face,x/qratio)
        slope-=weights[x]
    return 0

def dollar_issue(path,t):
    """Choose a whole-dollar face in multiples of five dollars near the optimum."""
    q=weighted_size(path,t)
    return max(0,min(face,round(q/500)*500))

def compress(pay):
    """Concentrate each week's cash near its mean repayment date.
    Retain both weekly principal and cent-days exactly."""
    w=Counter(dict(pay))
    for e in range(125,189,7):
        ds=[d for d in range(e-6,e+1)if business(d)]
        m=sum(w[d]for d in ds);p=sum(w[d]*d for d in ds)
        if not m:continue
        left=max(d for d in ds if d*m<=p)
        right=min(d for d in ds if d*m>=p)
        if left==right: replacement={left:m}
        else:
            g=right-left
            for d in ds:
                for n in range(g):
                    b,r=divmod(p-left*m-n*(d-left),g)
                    if not r and 0<=b<=m-n:
                        replacement=Counter({left:m-n-b,right:b})
                        replacement[d]+=n
                        break
                else:continue
                break
            else:continue
        for d in ds:w[d]=replacement.get(d,0)
        assert m==sum(w[d]for d in ds) and p==sum(d*w[d]for d in ds)
    return [[d,v]for d,v in sorted(w.items())if v]
