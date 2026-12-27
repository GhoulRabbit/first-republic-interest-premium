"""Replay all national, district and cumulative observations on daily ledgers.

The solver never enters here. All cash flows are integer cents, all unrounded
daily interest figures are in cent-basis-points prior to division by 3650000.
The daily rounding check is applied to the actual loans, after disaggregation.
"""
from benchmark import *
from fractions import Fraction as F
from collections import Counter
import sys

from maturity import groups,district,program_row,check_maturities
D=3650000
banks=range(1,13)
def split(guide):
    """Reserve a cent on the final day of each advance. Fill in loan order."""
    gs=list(groups())
    assert len(guide)==len(gs)
    for ids,dates0 in zip(gs,guide):
        a=loans[ids[0]]
        assert all(loans[j].o==a.o and loans[j].r==a.r and loans[j].f==a.f and
                   loans[j].fr==a.fr and district[j]==district[ids[0]] for j in ids)
        assert dates0==sorted(dates0) and len(dict(dates0))==len(dates0)
        assert all(type(d)==type(x)==int and x>0 and business(d) and a.o<d<=a.f for d,x in dates0)
        flows=Counter(dict(dates0))
        assert sum(flows.values())==sum(loans[j].v for j in ids)
        assert flows[a.f]>=len(ids)
        flows[a.f]-=len(ids)
        dt0=iter(sorted(flows));d=next(dt0)
        for j in ids:
            amount=loans[j].v-1
            curr=Counter({a.f:1})
            while amount:
                if not flows[d]:d=next(dt0)
                take=min(amount,flows[d])
                curr[d]+=take
                amount-=take
                flows[d]-=take
            yield j,curr
        assert not any(flows.values())
def within(x,y,multiple=1):
    assert 2*abs(x-y*multiple*K)<=multiple*K,(x/K/multiple,y)
def monthly(x,y):
    assert abs(x-y*100)<=50000,(x,y)
def recheck(rec,folder=Path('ledgers'),near='R'):
    assert rec['timing']=='SM' and rec['lag']==1 and rec['regional'] is True
    bps=rec['rate']; delay=rec.get('delay',0)
    assert type(bps)==int and ((99<=bps<=101 and delay==0) or (bps==104 and delay==1))
    guide=rec['payments']; cashfile=folder/(rec['cash']+'.json')
    co,cy=ordinary_days(cashfile)
    hf={};hf['F']=[0]*settled;fc=defaultdict(int)
    for c,moves in zip('SVR',guide[-3:]):
        o,f,v=window[c]; t0=dt[c] if c=='R' else o
        assert moves==sorted(moves) and len(moves)==len(dict(moves))
        assert all(type(t)==type(x)==int and business(t) and t<=f and t>o and x>0 and t>=t0 for t,x in moves)
        assert moves[-1][0]==f and sum(x for t,x in moves)==v
        pay=dict(moves); hf[c]=[0]*settled
        bank=2 if c=='S' else 12
        for d in range(t0,f):
            v-=pay.get(d,0);hf[c][d]=v
            assert v>0
            add=100*int(d>=dt[c]+int(c!='S'))
            co[bank,d]+=v
            cy[bank,d]+=v*(wr[d]['P']+add)
            fc[c]+=v*add
        assert v==pay[f]
    # Both the reported and the unrounded versions are saved for comparisons.
    n=reports[-1][0]+1
    ledger=[0]*n; income=[0]*n; rounded=[0]*n;ties=0
    bal=Counter();interest=Counter();seen=set()
    breakdown=Counter()
    for j,pay in split(guide[:-3]):
        assert j not in seen
        seen.add(j);b=loans[j].v;a=loans[j];i=district[j]
        program_row(a,i,pay,breakdown)
        assert pay[a.f]>=1
        for d in range(a.o,a.f):
            b-=pay.get(d,0)
            assert b>0
            extra=a.fr and d>=receivership
            add=bps*int(extra and d>=receivership+delay)
            z=b*(a.r+add)
            ties+=int(z%D==D//2)
            income[d]+=z;rounded[d]+=(z+D//2)//D
            ledger[d]+=b
            if d==finish:bal[i]+=b
            if d<finish:interest[i]+=z
            if extra:
                assert i==12 and d<settled
                hf['F'][d]+=b
                fc['F']+=b*add
        assert b==pay[a.f]
    check_maturities(breakdown,cashfile,hf,near)
    assert len(seen)==len(loans)
    assert ties==0,ties
    stock=[ledger[d]-x*100 for d,x,_ in reports]
    receipt=[sum(rounded[:d])-z*100 for d,_,z in reports]
    assert max(map(abs,stock+receipt))<=50000,(max(map(abs,stock)),max(map(abs,receipt)),[(i,x) for i,x in enumerate(receipt) if abs(x)>50000])
    for d,x,z in reports:monthly(ledger[d],x);monthly(sum(rounded[:d]),z)
    other=[sum(he[d] for he in hf.values())+fixed[d] for d in range(settled)]
    special=[b-(hf['F'][d] if d<settled else 0) for d,b in enumerate(ledger)]
    for daily,weekly in [(special,week),(other,lines)]:
        for d,x,m in weekly:
            within(daily[d],x)
            within(sum(daily[d-6:d+1]),m,7)
    for i in banks:
        within(co[i,begin],bopen[i-1]);within(co[i,finish],bend[i-1])
        within(sum(cy[i,d] for d in range(begin,finish)),bearn[i-1],D)
        within(bal[i],tfpstock[i-1]);within(interest[i],tfpincome[i-1],D)
    within(sum(interest.values()),4128,D)
    within(sum(bal.values()),129178)
    Y=[]; Q=[]; avgs=[]; leftovers=[]
    for k,h in enumerate(dates):
        yh=sum(cy[i,d] for i in banks for d in range(begin,h))
        within(yh,dinterest[k],D);within(sum(co[i,h] for i in banks),dstock[k])
        Y.append(F(yh,K*D));Q.append(Y[-1]-(Y[-2] if k else 0))
        if k==3:continue
        n=h-begin
        ed=sum(co[i,d] for i in banks for d in range(begin+1,h+1))
        eb=sum(ledger[:h+1]);nb=h-index('2023-03-13')+1
        within(ed,davg[k],n);within(eb,bavg[k],nb)
        avgs.append((F(ed,n*K),F(eb,nb*K)))
        if k:
            within(hf['F'][h],bf_acct[k])
            within(sum(hf[c][h] for c in 'SVR' if k!=1 or c not in near),109128 if k==1 else 70608)
            leftovers.append(tuple(F(hf[c][h],K) for c in 'SVRF'))
    fc['FR']=fc['F']+fc['R']
    fc['total']=fc['S']+fc['V']+fc['FR']
    return dict(fee={c:F(z,U) for c,z in fc.items()},Y=Y,Q=Q,avgs=avgs,
                stock=max(map(abs,stock)),receipt=max(map(abs,receipt)),ties=ties,
                roll=leftovers,first=[F(hf[c][receivership],K) for c in 'RF'],
                calendar=other,yearly=tuple(sum(cy[i,d] for d in range(begin,finish)) for i in banks),
                y0=[F(sum(income[:h]),K*D) for h in dates],
                cutoff=[F(sum(rounded[:h]),K) for h in dates])
def describe(out):
    print('fees',*(f'{c} {float(x):.3f}' for c,x in out['fee'].items()))
    for k in ('Y','Q','y0','cutoff','first'):
        print(k,*(f'{float(x):.7f}' for x in out[k]))
    for k in ('avgs','roll'):
        print(k,[tuple(round(float(v),6) for v in x) for x in out[k]])
    print('max errors (cents), ties',*[out[k] for k in ('stock','receipt','ties')])
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    for path in sys.argv[1:]:
        p=Path(path)
        describe(recheck(json.loads(p.read_bytes()),p.parent))
