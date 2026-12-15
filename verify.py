"""Solver-independent integer checks for every candidate payment date."""
from paths import *
import json,sys,hashlib
from fractions import Fraction

def assess(record,detail=False):
    surcharge=record.get('surcharge',100)
    assert type(surcharge)==int and (surcharge==100 or record['policy']=='witness')
    name=record['policy'];mode=record['mode'];s=record['sign']
    G=bundles(name,mode);eps=record['scale'];pi=record['pi']
    wide,mon=flags(mode)
    assert s in (1,-1) and type(eps)==int and eps>0
    limits=ranges(mode)
    assert len(pi)==len(limits) and len(G)==len(record['payments'])
    assert all(type(u)==int for u in pi)
    # One-day exposure shadow prices for each measurement row.
    daily=[pi[d//7+W]+(pi[d//7] if d%7==6 else 0)for d in range(7*W)]
    alt=daily.copy()
    alt[receivership:]=[0]*(len(alt)-receivership)
    if mon:
        for j,(t,_,__)in enumerate(reports):
            if t<len(daily):
                daily[t]+=pi[2*W+j]
                alt[t]+=pi[2*W+j]
    residual=[0]*len(daily)
    if runoff(mode):
        u=2*W+R
        for j,(t,_,__)in enumerate(other):
            residual[t]+=pi[u+j]
            if j:
                for d in range(t-6,t+1):residual[d]+=pi[u+N-1+j]
        alt=[x+y for x,y in zip(alt,residual)]
    acc=[]
    for row in [daily,alt,residual]:
        x=[0]
        for v in row:x.append(x[-1]+v)
        acc.append(x)
    cuts=cutoffs(mode)
    price_days=[sum(p for p,(t,z)in zip(pi[-len(cuts):],cuts)if d<t) for d in range(7*W)]
    inc0=[0];extra=[0]
    for d,q in enumerate(price_days):
        inc0.append(inc0[-1]+q)
        extra.append(extra[-1]+surcharge*q*(d>=receivership))
    low=sum(p*(lo if p>=0 else hi)for p,(lo,hi)in zip(pi,limits))
    val=face=events=eligible=0
    broad=[0]*(1+reports[-1][0])
    narrow=broad.copy();inc=broad.copy();rel=broad.copy()
    for (key,ids),schedule in zip(G,record['payments']):
        o,f,r,fr,*_=key
        v=bundle_mass(ids)
        m=dict(schedule)
        assert len(m)==len(schedule) and m.get(f,0)>=len(ids)
        assert all(type(t)==type(x)==int and x>0 for t,x in schedule)
        assert sum(m.values())==v
        curve=acc[fr]
        best=None
        for t,h,z in price(key,name,wide):
            adjusted=s*eps*h-curve[t]+curve[o]
            if cuts and fr!=2:adjusted-=r*(inc0[t]-inc0[o])+fr*(extra[t]-extra[o])
            best=adjusted if best is None else min(best,adjusted)
            val+=h*m.pop(t,0)
        assert not m and t==f
        low+=v*best
        face+=v*h
        events+=z*len(ids)
        eligible+=int(z>0)*len(ids)
        bal=v;m=dict(schedule)
        for d in range(o,f):
            bal-=m.get(d,0)
            if fr==2:
                rel[d]+=bal
                continue
            broad[d]+=bal
            if not fr or d<receivership:narrow[d]+=bal
            inc[d]+=bal*(r+surcharge*(fr and d>=receivership))
        assert bal==m.get(f,0)
    obs=[narrow[t]for t,_,__ in week]+[sum(narrow[t-6:t+1])for t,_,__ in week]
    if mon:obs.extend(broad[t]for t,_,__ in reports)
    if runoff(mode):
        values=[a-b+c for a,b,c in zip(broad,narrow,rel)]
        obs.extend(values[t]for t,_,__ in other)
        obs.extend(sum(values[t-6:t+1])for t,_,__ in other[1:])
    obs.extend(sum(inc[:t])for t,z in cuts)
    for k,(x,(lo,hi))in enumerate(zip(obs,limits)):
        assert lo<=x<=hi,(k,x,lo,hi)
    if name=='coupon':assert val==sum(inc)
    outer=Fraction(s*low,eps)
    unit=365000000
    gap=Fraction(s*(val-outer),unit)
    assert gap>=0
    if detail:
        for t,a,b in reports:
            print(day(t), round((b-sum(inc[:t])/365000000)/1e6,3),
                  round((b-sum(inc[:t+1])/365000000)/1e6,3),
                  round((broad[t]-narrow[t])/1e8,3))
    return dict(mode=mode,policy=name,sign=s,inner=Fraction(val,unit),outer=outer/unit,
                gap=gap,face=Fraction(face,unit),events=events,eligible=eligible)
