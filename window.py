"""Integer certificates for the rest of the discount window."""
from ordinary import *
from fractions import Fraction
def cash(path,interval=(begin,finish)):
    subset={int(j):row for j,row in json.loads(path.read_bytes()).items()}
    assert set(subset)<=set(range(len(ordinary)))
    billed=[0]*3;ledger=defaultdict(int);hold=defaultdict(int);ends=defaultdict(int)
    for j,a in enumerate(ordinary):
        row=subset.get(j,[[min(stop,a.f),a.v]])
        assert all(type(t)==type(v)==int and v>0 for t,v in row)
        moves=dict(row)
        assert len(moves)==len(row) and set(moves)<=set(possible(j))
        assert sum(moves.values())==a.v and min(stop,a.f) in moves
        p=a.v
        for t in range(max(a.t,start),min(stop,a.f)):
            p-=moves.get(t,0)
            ledger[t,a.c]+=p
            hold[a.unit,t]+=p
            if t in (begin,finish):
                ends[t,-1]+=p;ends[t,a.district_group]+=p
            if interval[0]<=t<interval[1]:billed[a.district_group]+=p*wr[t][a.c]
        assert p==moves[min(stop,a.f)]
    for a,b in anchors.items():assert hold[a]==b,(a,hold[a]-b)
    for d in range(start+6,stop,7):
        for c in wc:
            u,m=wks[d,c]
            assert abs(ledger[d,c]-K*u)<=K//2
            assert abs(sum(ledger[t,c] for t in range(d-6,d+1))-7*K*m)<=7*K//2
    for a,b in levels.items():assert abs(ends[a]-K*b)<=K//2,(a,ends[a]/K-b)
    return billed
def certify(path,key,sign):
    scale=10**8;label={'NY':0,'SF':1,'all':-1}[key]
    col=defaultdict(int);cell=defaultdict(int);discount=defaultdict(int)
    val=0;seen=set()
    for section,a,b,p in json.loads(path.read_bytes()):
        assert type(p)==int and (section,a,b) not in seen
        seen.add((section,a,b))
        # The search uses face minus actual. A multiplier on that reduction
        # therefore enters here with the opposite sign on the level.
        p=-p
        if section=='anchor':
            k=(int(a),int(b));col[k]=p
            val+=anchors[k]*p
        elif section=='annual':
            k=(int(a),int(b));cell[k]=p
            val+=K*levels[k]*p-abs(p)*K//2
        else:
            assert section in ('sum','close') and b in wc
            d=index(a);m=7 if section=='sum' else 1
            v=wks[d,b][m==7]
            val+=m*(K*v*p-abs(p)*K//2)
            for t in range(d+1-m,d+1):discount[t,b]+=p
    for j,a in enumerate(ordinary):
        dates=set(possible(j));best=None;acc=0
        for t in range(max(start,a.t),min(a.f,stop)+1):
            if t in dates:best=acc if best is None else min(best,acc)
            if t<min(a.f,stop):
                if label in (-1,a.district_group) and begin<=t<finish:
                    acc+=sign*scale*wr[t][a.c]
                acc-=col.get((a.unit,t),0)+cell.get((t,-1),0)+cell.get((t,a.district_group),0)+discount.get((t,a.c),0)
        val+=best*(a.v-1)+acc
    return Fraction(sign*val,scale*U)
