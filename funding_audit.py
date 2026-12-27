"""Second implementation of the policy frontier and the 15 loan replays.

Only certificate expansion is shared. Loan validation uses crosscheck's
independent cash-flow engine. This file derives balances from principal
changes, allocates cash directly, and searches every knot for the optimal
issue. Dates start on 1 January. Unit = 1/12 cent, exact.
"""
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
import csv
import crosscheck as c
from funding import read_case

if not __debug__:raise SystemExit('Enable assertions.')
def read(tag):
    with Path('funding',tag+'.csv').open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))
def check(x,y):assert str(x)==format(Q(y),'.8f'),(x,y)
t0=c.day('2023-05-02');end=c.day('2023-09-15');jun=c.day('2023-06-30')
dt=c.reference;K=12*c.K;D=c.D
M=50_000*K;Q0=49_400*K
bp=lambda t:600+25*(t>=c.day('2023-05-04'))+25*(t>=c.day('2023-07-27'))
def coupons(name,row,ordinary):
    obj,near=read_case(name);assert row['June_within15']==near
    a,b,v=c.witness(name,ordinary,model=obj,within15=near)
    assert int(row['max_congress_balance_error_cents'])==a
    assert int(row['max_congress_income_error_cents'])==b
    for col,y in zip('SVRF',v):assert y==row['P_'+col]
    balances={};dates={};rates={}
    for _,_,key,o,_,d,_,face,*_ in c.rows('discount'):
        u=c.day(d)
        if u<c.transfer+1:continue
        dates[key]=(c.day(o),u,int(face))
        rates[key]=lambda t:c.rates[t]['P']
    flows=dict(zip('SVR',obj['payments'][-3:]))
    for ids,items in zip(c.parts,obj['payments']):
        o,d,face,r,fr,i=c.loans[ids[0]]
        if fr and d>c.transfer:
            assert len(ids)==1
            dates[r]=(o,d,face);flows[r]=items
            rates[r]=lambda t,b=r:b
    starts={'S':dt+10,'V':dt+18,'R':dt+54,439:dt+53,466:dt+53}
    post={'S':dt+11,'V':dt+18,'R':dt+53,439:dt+53,466:dt+53}
    for key,(o,d,v) in dates.items():
        x={};m=Counter(dict(flows[key]))
        for u in range(o,d):
            v-=m[u-dt];x[u]=v
        balances[key]=x
    for key in 'SVR':
        for title,cut in [('full_',False),('post_',True)]:
            total=0
            for k in (['R',439,466] if key=='R'else [key]):
                total+=sum((rates[k](t)+100*(t>=starts[k]))*v
                           for t,v in balances[k].items()if not cut or t>=post[k])
            check(row[title+(key if key!='R'else 'FR')],Q(total,c.K*D))
    return {t:tuple(12*balances[k][t]for k in ('R',466,439))for t in range(t0,end)}
def path():
    observations={c.day(day):(int(x),int(m))for day,x,m in c.rows('line')}
    lo={};hi={}
    for t in range(t0,end):
        high=60900*K if t<jun else 466945*K//10-245415680029*12
        cap=min(high,M)
        hi[t]=(cap,M-cap,0)
        if t<jun:
            r=48244*K-431701882500*12
            lo[t]=(r,137605*K//10-5723*K,5723*K)
        elif t==end-1:
            lo[t]=(0,112755*K//10-5723*K,5723*K)
        else:
            w=t+(3-t)%7
            smaller=observations[w][0]*K-K//2
            gap=observations[w-7][0]*K+K//2-smaller
            extra=(observations[w][1]-observations[w][0])*7*K
            i=t
            while not c.transact(i):i-=1
            j=i+1
            while j<=w and not c.transact(j):j+=1
            numerator=min(gap*(j-i),max(0,extra-(i-w+6)*gap))
            assert numerator%(j-i)==0
            amount=smaller+numerator//(j-i)-1091285*K//10
            lo[t]=(amount-137615*K//10,137615*K//10-5723*K,5723*K)
    return lo,hi
def pay(components,t,cash,idle=0):
    total=0
    for available,price in zip(components,(bp(t),566,539)):
        used=min(cash,available);cash-=used;total+=used*price
    return total+idle*cash
def knots(rows,endcash):
    x={0,endcash}
    for p in rows:
        for r,h,l in p.values():
            for v in (r,r+h,r+h+l):
                x.add(min(endcash,v))
    return sorted(x)
def bound(low,high):
    q=knots([low,high],M)
    worst=0
    for idle in (0,539):
        g=[0]*len(q)
        for t in reversed(range(t0,end)):
            for i,x in enumerate(q):
                g[i]+=pay(high[t],t,x,idle)-pay(low[t],t,x,idle)
            if c.transact(t):
                assert min(g)>=0
                worst=max(worst,max(g))
    return len(q),format(Q(worst,K*D),'.8f')
def trial(path,amount):
    s=0;out={}
    for t in reversed(range(t0,end)):
        s+=pay(path[t],t,amount)*247-4445*25*amount
        if c.transact(t):out[t]=Q(s,247*K*D)
    return out
def best(path):
    x={}
    for q in knots([path],Q0):
        for day,value in trial(path,q).items():
            if day not in x or (value,-q)>x[day]:x[day]=(value,-q)
    return {t:(v,-c)for t,(v,c)in x.items()}
def run():
    ordinary=c.ordinary_book()
    paths={}
    for row in read('witnesses'):
        name=row['case']
        paths[name]=p=coupons(name,row,ordinary)
        v=trial(p,Q0)
        check(row['gain_May2'],v[t0]);check(row['gain_Sep14'],v[end-1])
        print(name,'cash flows, valuations and public accounts verified')
    assert len(paths)==15
    lo,hi=path()
    low=bound(lo,paths['envelope']);high=bound(paths['ceiling'],hi)
    print('Uniform checks',low,high)
    assert low==(164,'0.85716708') and high==(8,'0.78418365')
    a=best(lo);b=best(paths['envelope'])
    names=['floor_R','adverse_R','favorable_R','ceiling_R','adverse_S','favorable_S',
           'post_case','gross_case','favorable_case','adverse_last']
    curves=[trial(p,Q0)for p in (lo,paths['envelope'],paths['ceiling'],hi,
            *[paths[k]for k in ('inactive','active','post','cover','early','shortfall')])]
    rows=read('frontier')
    assert [c.day(row['date'])for row in rows]==sorted(a) and len(a)==94
    for row in rows:
        t=c.day(row['date'])
        for key,z in zip(names,curves):check(row[key],z[t])
        n=int(row['issue_R_USD'])
        assert n==5*round(Q(a[t][1]*250,247*12*500))
        z=trial(lo,n*1200*247//250)[t]
        check(row['guarantee_R'],z);check(row['opt_upper_R'],b[t][0])
        assert 0<=b[t][0]-z<Q(3,4)
    print('Direct priority allocation and exhaustive size search agree for 94 dates.')
if __name__=='__main__':run()
