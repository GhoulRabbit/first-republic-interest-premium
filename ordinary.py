"""Ordinary discount credit, its draw-date restrictions and interest."""
from receiver import *
import json
start=index('2022-12-29')
stop=index('2024-01-04')
begin=index('2022-12-31');finish=index('2023-12-31')
levels={(begin,-1):5276,(begin,0):1069,(begin,1):1307,(finish,-1):3473,(finish,0):122,(finish,1):1055}
earnings={-1:6284,0:1343,1:4827}
assert day(start).weekday()==3 and stop-start==371
W0=(stop-start)//7
wc='PQS'
wks={(index(d),c):(int(x),int(y)) for d,c,x,y in rows('window_week')}
wr={index(d):dict(zip(wc,map(int,(p,q,s)))) for d,p,q,s in rows('window_rates')}
assert len(wr)==stop-start and len(wks)==(W0+1)*4
hol=set(map(index,'2023-01-02 2023-01-16 2023-02-20 2023-05-29 2023-06-19 2023-07-04 2023-09-04 2023-10-09 2023-11-23 2023-12-25 2024-01-01'.split()))
def open_day(t):return day(t).weekday()<5 and t not in hol
for t in range(start,stop):
    if t in primary:assert primary[t]==wr[t]['P']
    if (t-start)%7:assert wr[t]==wr[t-1]
class Draw(NamedTuple):
    book:str
    row:int
    unit:int
    district:int
    t:int
    f:int
    c:str
    v:int
    anchor:int
    @property
    def district_group(self):return 0 if self.district==2 else (1 if self.district==12 else 2)
    def code(self):return self.book+'-'+str(self.row)
universe=[Draw(q,int(n),int(b),int(g),index(t),index(f),c,int(x),int(y)) for q,n,b,g,t,f,c,x,y in rows('surround')]
assert len(universe)==13345
# Remove all Signature and Silicon Valley bridge rows, including the short advances.
# First Republic's $60.9bn stays in primary credit until the May 1 transfer.
bridge={(f'2023_q{q}',int(n)):c for q,n,c,*_ in rows('discount') if c in 'SV'}
assert len(bridge)==15
assert len([u for u in universe if (u.book,u.row) in bridge])==len(bridge)
extra=defaultdict(int)
for u in universe:
    c=bridge.get((u.book,u.row))
    if not c:continue
    assert (u.district,c) in ((2,'S'),(12,'V'))
    extra[u.district_group]+=sum(wr[t]['P']*u.v for t in range(u.t,min(u.f,dt[c])))
assert sum(extra.values())==87337000000000000
def restrict(u):
    if u.code()=='2023_q2-678':
        assert u.v==60900*K and u.f==end['R']
        return u._replace(f=receivership)
    return u
ordinary=[restrict(u) for u in universe if (u.book,u.row) not in bridge]
anchors={};alive=defaultdict(list)
for j,a in enumerate(ordinary):
    assert a.t<start or open_day(a.t)
    assert a.f>=stop or open_day(a.f)
    if a.t>=start:assert anchors.setdefault((a.unit,a.t),a.anchor)==a.anchor
    alive[a.unit].append(j)
gaps={}
firstfree=[max(a.t+1,start) for a in ordinary]
for (b,t),v in anchors.items():
    ids=[j for j in alive[b] if ordinary[j].t<=t<ordinary[j].f]
    gap=sum(ordinary[j].v for j in ids)-v
    assert gap>=0
    if gap:gaps[b,t]=(gap,[j for j in ids if ordinary[j].t<t])
    else:
        for j in ids:firstfree[j]=max(t+1,firstfree[j])
def possible(j):
    a=ordinary[j]
    return [t for t in range(firstfree[j],min(a.f,stop)) if open_day(t)]+[min(a.f,stop)]
def annual_cost(a,cut=None,interval=(begin,finish)):
    p,q=interval
    return sum(wr[t][a.c] for t in range(max(p,a.t),min(q,a.f if cut is None else cut)))
def amount(lo=False,interval=(begin,finish)):
    value=[0,0,0]
    for j,a in enumerate(ordinary):
        upper=annual_cost(a,interval=interval)
        lower=annual_cost(a,possible(j)[0],interval)
        value[a.district_group]+=(lower if lo else upper)*(a.v-1)+upper
    return value
