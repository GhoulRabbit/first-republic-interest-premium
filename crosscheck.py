"""Second implementation of the five cuts, eight stored ledgers and two derived paths.

No project imports. Here day 0 is Jan 1, 2023. A grouped cash flow is
split by intersections of cumulative amounts, and the ordinary book
is kept as principal changes. The cut calculation uses the original
individual rows and no reserve. Run at the root with Python 3.12.
"""
from collections import Counter,defaultdict
from pathlib import Path
from datetime import date
from fractions import Fraction as Q
from itertools import accumulate
import csv,json,sys
if not __debug__:raise SystemExit('Assertions required.')
def rows(tag):
    with Path('data',tag+'.csv').open('r',encoding='utf8',newline='') as f:
        it=csv.reader(f);next(it)
        return list(it)
def day(x):return (date.fromisoformat(x)-date(2023,1,1)).days
def load(folder,key):
    return json.loads(Path(folder,key+'.json').read_bytes())
holidays=set(map(day,('2023-01-02 2023-01-16 2023-02-20 2023-05-29 2023-06-19 2023-07-04 2023-09-04 2023-10-09 '
 '2023-11-23 2023-12-25 2024-01-01 2024-01-15 2024-02-19 2024-05-27 2024-06-19 2024-07-04 2024-09-02 '
 '2024-10-14 2024-11-11 2024-11-28 2024-12-25 2025-01-01 2025-01-20 2025-02-17').split()))
def transact(t):return (t-1)%7<5 and t not in holidays
D=3650000;K=10**8
reference=day('2023-03-09');transfer=day('2023-05-01')
qs=[day(d) for d in ('2023-03-31','2023-06-30','2023-09-30','2023-12-31')]
matur=[];loans=[];by=defaultdict(lambda:defaultdict(list))
for x,(district,) in zip(rows('loans'),rows('district'),strict=True):
    j,o,mat,f,_,fr,v,r,_=x;ot,ft=day(o),day(f)
    matur.append(day(mat))
    slots=tuple(sum(day(mat)-t>k for k in (15,90,365)) if ot<=t<ft and (not int(fr) or t<transfer) else -1 for t in qs)
    i=len(loans)
    loans.append((ot,ft,int(v),int(r),int(fr),int(district)))
    by[ot,ft,r,fr][int(district),slots].append(i)
parts=[m[j] for m in by.values()for j in sorted(m)]
assert len(parts)==6110 and len(loans)==9812
weeks=[(day(d),int(x),int(y)) for d,x,y in rows('h41')]
congress=[(day(d),int(x)*100,int(y)*100) for d,x,_,y,*a in rows('reports')]
def cut(name,weekday=True):
    rec=load('certs',name)
    assert len(weeks)==105 and len(congress)==26
    p=Counter(dict(rec['nz']));s=rec['rate'];a=transfer+rec['delay']
    h=Counter();b=Counter();f=Counter();i=Counter()
    def post(t,z,w):
        return t*z-abs(t)*w if z>=w else min(0,t*(z+w))
    left=0
    for j,(t,x,y) in enumerate(weeks):
        l=p[j];v=p[105+j]
        left+=post(l,x*K,K//2)+post(v,7*y*K,7*K//2)
        h[t]+=l
        for d in range(t-6,t+1):h[d]+=v
    assert not any(p[j]for j in range(236,312))
    for j,(t,x,y) in enumerate(congress):
        rho=sum(max(0,min(t,e)-o)for o,e,*_ in loans)*(D//2)
        v=p[312+j];z=p[210+j]
        left+=post(z,x,50000)+post(v,y*D,50000*D+rho)
        b[t]+=z
        for d in range(reference,t):i[d]+=v
    columns=rows('quarterly')
    for k,(which,j) in enumerate(rec['extra']):
        t=qs[j];v=p[338+k]
        if which=='ba':
            n=t-day('2023-03-13')+1
            left+=post(v,int(columns[j][10])*K*n,n*K//2)
            for d in range(day('2023-03-13'),t+1):b[d]+=v
        else:
            assert which=='fs' and j==1 and v>0
            left+=v*(int(columns[j][5])*K-K//2)
            f[t]+=v
    right=0
    def prefix(y):
        return [0]+list(accumulate(y[d]for d in range(820)))
    hp,bp,fp,ip=map(prefix,[h,b,f,i])
    for o,e,v,r,fr,_ in loans:
        m=None
        for t in range(o+1,e+1):
            if weekday and not transact(t):continue
            alive=fr and t>transfer
            aux=ip[t]-ip[a] if alive and t>a else 0
            assert aux<=0 if s in (102,105) else aux>=0
            u=bp[t]-bp[o]+hp[transfer if alive else t]-hp[o]+(ip[t]-ip[o])*r+s*aux
            if alive:u+=fp[t]-fp[transfer]
            m=u if m is None else max(m,u)
        right+=m*v
    return Q(left-right,K*rec['scale'])

def near(x,c,m=1):
    assert 2*abs(x-int(c)*K*m)<=K*m,(x,c,m)
def changes(c,rows0,o,v):
    c[o]+=v
    for t,x in rows0:c[t]-=x
def daily(c,a,b):
    value=sum(z for t,z in c.items() if t<a)
    out={}
    for t in range(a,b):
        value+=c[t]
        out[t]=value
    return out
rates={day(d):dict(zip('PQS',map(int,q))) for d,*q in rows('window_rates')}
def ordinary_book():
    terms={(q,j):day(a)for q,j,a in rows('maturity')}
    mm=Counter()
    part=load('ledgers','ordinary')
    marks={};unit=defaultdict(Counter);inc=defaultdict(Counter);principal=defaultdict(Counter)
    n=0
    for q,j,k,i,begin,end,c,amount,live in rows('surround'):
        o,e,v=day(begin),day(end),int(amount)
        if (q,j) in short:continue
        if q=='2023_q2' and j=='678':e=transfer
        e=min(368,e)
        flows=[(d+reference,v0) for d,v0 in part.get(str(n),[[e-reference,v]])];n+=1
        assert sum(x for t,x in flows)==v and max(t for t,x in flows)==e
        for t,x in flows:assert x>0 and t>o and (transact(t) or t==368)
        for t in [-1]+qs:
            if o<=t<e:
                r=terms[q,j]-t
                assert 1<=r<=90
                m=sum(x for d,x in flows if d>t)
                mm[int(i),t,1+int(r>15)]+=m
                mm[13,t,1+int(r>15)]+=m
        changes(unit[k],flows,o,v)
        if o>=-3:marks[k,o]=int(live)
        changes(inc[int(i),c],flows,o,v)
        changes(principal[c],flows,o,v)
    assert n==13330 and all(sum(v for t,v in unit[k].items() if t<=d)==val for (k,d),val in marks.items())
    p={c:daily(v,-3,368)for c,v in principal.items()}
    for date0,c,x,m in rows('window_week'):
        if c=='J' or day(date0)<0:continue
        d=day(date0)
        near(p[c][d],x);near(sum(p[c][t]for t in range(d-6,d+1)),m,7)
    val=defaultdict(Counter);cost=defaultdict(Counter)
    for (i,c),z in inc.items():
        for t,v in daily(z,-1,365).items():
            val[i][t]+=v;cost[i][t]+=v*rates[t][c]
    for i,s,t,u,w,*rem in rows('annual_maturity'):
        for h,x,y in [(-1,s,t),(364,u,w)]:
            near(mm[int(i),h,1],x);near(mm[int(i),h,2],y)
    return (val,cost),mm
short={('2023_q'+q,j):c for q,j,c,*_ in rows('discount') if c!='R'}
assert len(short)==15
def two_rows(p,later):
    # In each block allocate *R* to the cheapest or dearest remaining
    # eligible slots after reserving both final cents. V takes the rest.
    # This procedure does not use the general calendar algorithm.
    a,b=[Counter(dict(r)) for r in p[-2:]]
    assert sum(a.values())==126500*K and sum(b.values())==60900*K
    orig=a+b
    sep=day('2023-09-15')-reference
    nov=day('2023-11-30')-reference
    jun=day('2023-06-30')-reference
    new=Counter({d:b[d]for d in b if d<=transfer-reference})
    for l,h in ((transfer-reference,jun),(jun,nov)):
        target=sum(x for d,x in b.items() if l<d<=h)
        if h==nov:
            target-=1
            new[sep]=1
        ds=sorted((d for d in orig if l<d<=min(sep,h)),reverse=not later)
        for d in ds:
            z=min(target,orig[d]-new[d])
            assert z>=0
            if z:new[d]+=z
            target-=z
        assert target==0
    other=orig-new
    assert new+other==orig and max(new)==sep and max(other)==nov
    for date0 in (jun,sep,nov):
        assert sum(new[d] for d in new if d<=date0)==sum(b[d] for d in b if d<=date0)
    p[-2:]=[sorted(r.items()) for r in (other,new)]
def witness(tag,base,model=None,within15="R"):
    base,mm=base
    bt=Counter()
    twins=tag in ('valley_later','valley_earlier')
    row=load('ledgers','may1_100' if twins else tag) if model is None else model
    p=row['payments']
    if twins:two_rows(p,tag=='valley_later')
    assert len(p)==6113 and row['lag']==1 and row['timing']=='SM'
    vals,costs=[{j:r.copy() for j,r in book.items()}for book in base]
    other=Counter();charge=Counter();xtra=defaultdict(Counter)
    starts={'S':day('2023-03-19'),'V':day('2023-03-27'),'R':transfer+1}
    for q,j,key,o,_,e,_,v,_,_ in rows('discount'):
        t=day(o);e=day(e);v=int(v)
        if e<=transfer and key=='R':continue
        if e>=starts[key]:
            t=transfer if key=='R' else t
            flow=[(d+reference,z) for d,z in p[-3+'SVR'.index(key)]]
            assert all(t<=d<=e and transact(d) and z>0 for d,z in flow)
            assert e==max(d for d,z in flow) and sum(z for d,z in flow)==v
        else:flow=[(e,v)]
        change=Counter();changes(change,flow,t,v)
        i=2 if key=='S' else 12
        for u,money in daily(change,t,e).items():
            add=100 if u>=starts[key] else 0
            vals[i][u]+=money;costs[i][u]+=(rates[u]['P']+add)*money
            xtra[key][u]+=money;other[u]+=money;charge[key]+=add*money
    amount=Counter();h=Counter();receipts=Counter();bb=Counter();yy=Counter()
    for ids,part in zip(parts,p):
        moves=[(d+reference,x)for d,x in part]
        assert moves[-1][0]==loans[ids[0]][1] and moves[-1][1]>=len(ids)
        assert all(x>0 and transact(d) and loans[ids[0]][0]<d<=moves[-1][0] for d,x in moves)
        # Layout of a group: all but one cent of each original loan.
        bounds=list(accumulate([x for t,x in moves]));bounds[-1]-=len(ids)
        sub=0
        for j in ids:
            o,e,v,r,fr,i=loans[j];prev=sub;sub+=v-1
            for (d,x),l,u in zip(moves,[0]+bounds,bounds):
                pay=max(0,min(sub,u)-max(prev,l))+(d==e)
                if not pay:continue
                assert d<=e and pay<=v
                for h0 in qs:
                    if o<=h0<d and not (fr and h0>=transfer):
                        n=matur[j]-h0
                        q=next(k for k,bound in enumerate([15,90,365,1830]) if n<=bound)
                        bt[h0,i,q]+=pay;bt[h0,13,q]+=pay
                for t in range(o,d):
                    extra=fr and t>=transfer
                    add=row['rate'] if extra and t>=transfer+row['delay'] else 0
                    if extra:
                        other[t]+=pay;xtra['F'][t]+=pay;charge['F']+=add*pay
                    else:h[t]+=pay
                    if t<364:yy[i]+=pay*(r+add)
                    elif t==364:bb[i]+=pay
                    amount[t]+=pay
            # Compute daily rounding from the linked, integer loan balance.
            q=0
            for t in range(o,e):
                while moves[q][0]<=t:q+=1
                paid=(bounds[q-1] if q else 0)-prev
                bal=v-min(v-1,max(0,paid))
                z=bal*(r+(row['rate'] if fr and t>=transfer+row['delay'] else 0))
                assert z%D!=D//2
                receipts[t]+=(z+D//2)//D
        assert sub==bounds[-1]
    for calendar,tab in [(h,weeks),(other,[(day(d),int(x),int(m)) for d,x,m in rows('line')])]:
        for t,x,m in tab:
            near(calendar[t],x);near(sum(calendar[d]for d in range(t-6,t+1)),m,7)
    a=max(abs(amount[t]-x)for t,x,_ in congress)
    b=max(abs(sum(receipts[d]for d in range(t))-y)for t,_,y in congress)
    assert a<=50000 and b<=50000
    for j,_,start,end,total,q,z in rows('annual'):
        i=int(j);ids=[i] if i<13 else range(1,13)
        near(sum(vals[k][-1] for k in ids),start);near(sum(vals[k][364] for k in ids),end)
        near(sum(costs[k][d] for k in ids for d in range(-1,364)),total,D)
        near(sum(bb[k] for k in ids),q);near(sum(yy[k] for k in ids),z,D)
    for t,(_,a1,a2,*tab) in zip(qs,rows('quarter_maturity')):
        near(mm[13,t,1]+(sum(xtra[c][t] for c in within15) if t==qs[1] else 0),a1)
        near(mm[13,t,2],a2)
        for q,number in enumerate(tab):near(bt[t,13,q],number)
    for i,_,_,_,_,*tab in rows('annual_maturity'):
        for q,number in enumerate(tab):near(bt[364,int(i),q],number)
        assert not bt[364,int(i),3]
    for t,u in zip(qs,rows('quarterly')):
        near(sum(vals[i][t] for i in vals),u[1])
        near(amount[t],u[2])
        near(sum(xtra[c][t] for c in 'SVR' if t!=qs[1] or c not in within15),u[4]);near(xtra['F'][t],u[5])
        near(sum(costs[i][d] for i in costs for d in range(-1,t)),u[6],D)
        near(sum(vals[i][d] for i in vals for d in range(t+1)),u[9],t+1)
        near(sum(amount[d] for d in range(t+1)),u[10],t-day('2023-03-13')+1)
    return a,b,[f'{Q(charge[c],D*K):.8f}'for c in 'SVRF']
def main():
    for tag in ['d0_98','d0_102','d1_103','d1_105','delay_check']:
        q=cut(tag);assert q>0
        print(tag,f'{q:.9f}')
    base=ordinary_book()
    cases=list(csv.DictReader(Path('cases.csv').read_text(encoding='ascii').splitlines()))
    found=0
    for r in cases:
        tag=r['case']
        a,b,y=witness(tag,base)
        assert [a,b]==[int(r['error_stock_cent']),int(r['error_interest_cent'])] and y==[r[s+'_m']for s in 'SVRF']
        print(tag,a,b,*y,flush=True)
        found+=1
    assert found==10
if __name__=='__main__':main()
