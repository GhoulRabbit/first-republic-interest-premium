"""Independent reconstruction of the five examples and both rate exclusions.

Uses the CSVs directly. No imports of the research or primary verification modules.
"""
import csv,json
from collections import defaultdict
from datetime import date,timedelta
from pathlib import Path
from fractions import Fraction

if not __debug__:raise SystemExit('Run without -O')
def read(name):
    with open('data/'+name+'.csv',encoding='ascii')as f:
        return list(csv.DictReader(f))
d0=date(2023,3,9)
def day(x):return (date.fromisoformat(x)-d0).days
start=day('2023-05-01')
end=day('2023-11-30')
loans=read('loans')
h=read('h41')
m=read('reports')
g=read('other')
ds=[day(x['asof'])for x in m]
groups=defaultdict(list)
for a in loans:
    k=day(a['advance']),day(a['final']),int(a['basis_points']),bool(int(a['first_republic']))
    groups[k].append(int(a['principal_cents']))
# Calendar inferred for origination year from actual borrowing days.
opened={day(a['advance'])for a in loans}
late={'2024-05-27','2024-06-19','2024-07-04','2024-09-02','2024-10-14','2024-11-11',
      '2024-11-28','2024-12-25','2025-01-01','2025-01-20','2025-02-17'}
opened.update(i for i in range(max(opened)+1,736) if (d0+timedelta(i)).weekday()<5 and
              str(d0+timedelta(i))not in late)
assert len(groups)==3486 and len(h)==105 and len(ds)==26
def inspect(k):
    name='runrounded_'+('premium_lo'if k==100 else str(k))
    rec=json.loads(Path('proofs',name+'.json').read_text())
    assert rec.get('surcharge',100)==k
    plans=rec['payments']
    assert len(plans)==len(groups)+1
    principal=[0]*800;interest=[0]*800;frloan=[0]*800
    for ((a,t,r,fr),orig),parts in zip(groups.items(),plans):
        # Allocate by overlap on the cumulative principal axis.
        cuts=[];x=0
        for dt,z in parts:
            assert dt in opened and a<dt<=t and type(z)==int and z>0
            v=z-(len(orig)if dt==t else 0)
            assert v>=0
            cuts.append((dt,x,x+v))
            x+=v
        assert x==sum(orig)-len(orig)
        x=0
        for v in orig:
            y=x+v-1
            sunk={dt:max(0,min(y,u)-max(x,l)) for dt,l,u in cuts}
            b=v
            for d in range(a,t):
                b-=sunk.get(d,0)
                assert b>0
                principal[d]+=b
                moved=fr and d>=start
                if moved:frloan[d]+=b
                q,rem=divmod(b*(r+k*moved),3650000)
                assert rem!=1825000
                interest[d]+=q+(rem>1825000)
            assert b==sunk.get(t,0)+1
            x=y
    def line(rows,values,omit=False):
        for j,row in enumerate(rows):
            d=day(row['wednesday'])
            assert abs(values[d]-int(row['close_millions'])*10**8)<=50000000
            if j or not omit:
                assert abs(sum(values[d-6:d+1])-7*int(row['average_millions'])*10**8)<=350000000
    line(h,[a-b for a,b in zip(principal,frloan)])
    residual=228218*10**8
    other=frloan.copy()
    pay=dict(plans[-1])
    assert sum(pay.values())==residual and all(t in opened and day('2023-05-03')<=t<=end and v>0 for t,v in pay.items())
    for d in range(day('2023-05-03'),end+1):
        residual-=pay.get(d,0)
        other[d]+=residual
    line(g,other,True)
    errors=[]
    for d,row in zip(ds,m):
        a=principal[d]-int(row['balance_usd'])*100
        b=sum(interest[:d])-int(row['accrual_usd'])*100
        assert max(abs(a),abs(b))<50000
        errors.append((abs(a),abs(b)))
    print(k,'bp',max(a for a,b in errors),max(b for a,b in errors),'cents')
def prefix(seq):
    v=[0]
    for z in seq:v.append(v[-1]+z)
    return v
def dual(code):
    pp=json.loads(Path('prices','rounded_'+code+'.json').read_text())
    p=pp['pi']
    assert len(p)==262
    values=[]
    for col,k in [('close_millions',1),('average_millions',7)]:
        for z in h:values.append((int(z[col])*10**8*k,50000000*k))
    for z in m:values.append((int(z['balance_usd'])*100,50000))
    for t,z in zip(ds,m):
        n=sum(len(v)*max(0,min(t,f)-a)for (a,f,r,fr),v in groups.items())
        values.append((int(z['accrual_usd'])*365000000,(100000+n)*1825000))
    floor=sum(min(q*max(0,z-u),q*(z+u))for q,(z,u)in zip(p,values))
    # Closed-form interval contribution of each dollar to each row family.
    stock=prefix([p[105+d//7]+(p[d//7]if d%7==6 else 0)for d in range(735)])
    balance=prefix([sum(v for t,v in zip(ds,p[210:236])if t==d)for d in range(735)])
    coupon=[sum(v*min(t,d)for t,v in zip(ds,p[236:]))for d in range(736)]
    slopes=0;fixed=floor;pairs=[]
    for (a,f,r,fr),vv in groups.items():
        opt=[]
        for t in range(a+1,f+1):
            if t not in opened:continue
            hstop=min(t,start)if fr else t
            val=stock[hstop]-stock[a]+balance[t]-balance[a]+r*(coupon[t]-coupon[a])
            slope=coupon[t]-coupon[start] if fr and t>start else 0
            opt.append((val,slope))
        v=sum(vv)
        if f>start and fr:pairs.append((v,opt))
        else:fixed-=v*max(a for a,b in opt)
        slopes+=v*max(b for a,b in opt)
    assert len(pairs)==2
    def gap(t):return fixed-sum(v*max(a+t*b for a,b in opt)for v,opt in pairs)
    if code=='97.0':
        assert min(gap(0),gap(Fraction(195,2)))>0
        min_grid=min(gap(0),gap(97))
    else:
        assert slopes<=0 and gap(Fraction(513,5))>0
        min_grid=gap(103)
    assert min_grid>11000*365000000*sum(abs(v) for v in p[236:])
    print(code,'strict grid exclusion and USD 11000 allowance verified')
if __name__=='__main__':
    for k in range(98,103):inspect(k)
    dual('97.0');dual('103.0')
    print('Independent replay passed.')
