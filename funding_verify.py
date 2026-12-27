"""Validate every dated policy bound. All comparisons are exact.
Run from the repository root. The optional --write regenerates CSV tables.
"""
import csv, io, sys
from fractions import Fraction as F
from pathlib import Path
import funding as f
from funding_bounds import (m, ceiling_path, checking_data, income_limits,
                            clearance, check_extrema, all_dates_capacity)
import expanded

names='envelope ceiling active inactive vonly may1_100 post cover cover_s early shortfall mass early_R late_R interior'.split()
K,D,note,ratio=f.K,f.D,f.face,f.eta

def fmt(x):return format(F(x),'.8f')
def printrow(*args):print(' '.join(fmt(x)if type(x) is F else str(x)for x in args))
def save(name,header,rows):
    stream=io.StringIO()
    w=csv.writer(stream,lineterminator='\n')
    w.writerow(header.split())
    for row in rows:w.writerow([fmt(x) if type(x)is F else str(x)for x in row])
    path=Path('funding',name+'.csv')
    text=stream.getvalue().encode()
    if '--write' in sys.argv:path.write_bytes(text)
    else:assert path.read_bytes()==text,path
def checks():
    vals=checking_data()
    printrow('June lower/upper, late V, V-only, Sep Fri, FR Fri',*vals)
    for k,v in income_limits().items():printrow(k,v)
    outerlo=f.orig();outerhi=ceiling_path()
    net={};data={};requests=[];cases={}
    for name in names:
        obj,near=f.read_case(name)
        cases[name]=obj
        assert obj['rate']==100 and obj['delay']==0 and obj['cash']=='ordinary'
        y=expanded.recheck(obj,near=near)
        sl=clearance(obj,near,y)
        x=f.balances(obj)
        net[name]=path=f.actual(x)
        full,post=f.bills(x)
        fee={c:v/10**6 for c,v in y['fee'].items()}
        assert all(v>0 for v in fee.values())
        if name in ('envelope','ceiling'):
            assert sl>399
        if name in ('cover','cover_s','early','shortfall'):
            assert all(full[c]<=f.expenses[c]for c in 'SVR')
        if name=='post':
            assert post['V']<=f.expenses['V']<full['V'] and full['R']<=f.expenses['R']
        if name=='may1_100':
            assert all(post[c]<=f.expenses[c] for c in 'VR')
            assert fee['V']*2<fee['total']
        data[name]=(x,y,fee,full,post)
        requests.append([name,near,*[fee[c]for c in ('S','V','R','F','FR','total')],
            *[full[c]for c in 'SVR'],*[post[c]for c in 'SVR'],m(x['R'][113]),m(x['R'][189]),
            m(path[189][-1]),f.value(path,54),f.value(path,189),sl,y['stock'],y['receipt']])
        printrow(name,near,'full',*[full[c]for c in 'SVR'],'post',*[post[c]for c in 'SVR'],
                 'gain',f.value(path,54),f.value(path,189))
    save('witnesses','case June_within15 P_S P_V P_R P_F P_FR P_all full_S full_V full_FR '
         'post_S post_V post_FR Jun_R Sep14_R Sep14_R_plus_F gain_May2 gain_Sep14 slack_cents '
         'max_congress_balance_error_cents max_congress_income_error_cents',requests)
    for key in ('early_R','late_R'):
        assert cases[key]['payments'][:-2]==cases['interior']['payments'][:-2]
        assert all(data[key][1][field]==data['interior'][1][field]
                   for field in data[key][1] if field not in ('fee','roll'))
        assert data[key][1]['fee']['total']==data['interior'][1]['fee']['total']
    assert min(f.curve(net['late_R'],qratio=F(987,1000)).values())>0
    assert max(f.curve(net['early_R'],qratio=1).values())<0
    printrow('District-matched spread',f.value(net['late_R'],54)-f.value(net['early_R'],54))
    assert data['active'][1]['calendar']==data['inactive'][1]['calendar']
    for a,b in [('active','inactive'),('envelope','ceiling')]:
        assert cases[a]['payments'][:-3]==cases[b]['payments'][:-3]
    assert F(3*266*650,2*D)<1 and F((190-54)*650,2*D)<F('.013')
    innerlo,innerhi=net['envelope'],net['ceiling']
    low=check_extrema(outerlo,innerlo,'.858')
    high=check_extrema(innerhi,outerhi,'.785')
    for x,(count,(gap,t,q)) in zip(('lower','upper'),(low,high)):
        printrow('Uniform',x,count,gap,f.day(t),m(q))
    assert low[0]==164 and high[0]==8
    assert low[1][0]<F('.8572') and high[1][0]<F('.7842')
    printrow('Capacity, adverse limits, idle yield',*all_dates_capacity(net['shortfall']))
    lo_ratio=F(987,1000)
    assert min(f.curve(net['active'],qratio=lo_ratio).values())>0
    assert max(f.curve(net['inactive'],qratio=1).values())<0
    assert min(f.curve(innerhi,qratio=lo_ratio).values())>0
    guaranteed=f.curve(outerlo,qratio=lo_ratio)
    losses=f.curve(innerlo,qratio=1)
    assert min(v for t,v in guaranteed.items()if t<=116)>0
    assert max(v for t,v in losses.items()if t>=118)<0
    printrow('Near R: smallest gain to July 3 and largest adverse gain thereafter',
             min(v for t,v in guaranteed.items()if t<=116),max(v for t,v in losses.items()if t>=118))
    printrow('Near S: May 2 spread',f.value(net['active'],54)-f.value(net['inactive'],54))
    assert min(f.curve(net['early']).values())>0
    limits=(108147,104932,111038)
    policy={k:f.exposed(k*K)for k in limits}
    for k,day in zip(limits,('2023-07-07','2023-07-21','2023-06-23')):
        path=f.curve(policy[k])
        assert all((v>0)==(d<=f.index(day))for d,v in path.items())
        printrow('Expense condition',k,day,min(v for v in path.values()if v>0))
    for h,day in [('post','2023-07-14'),('cover','2023-08-04')]:
        c=f.curve(net[h]); assert max(v for d,v in c.items()if d>f.index(day))<0
    grid=[];gap=[];unclassified=f.cheap_lower()
    left=f.curve(outerlo);right=f.curve(innerlo)
    for t in f.plausible:
        n=f.dollar_issue(outerlo,t)
        lowopt=f.value(outerlo,t,n)
        upopt=f.value(innerlo,t,f.weighted_size(innerlo,t))
        assert n%500==0 and 0<lowopt<=upopt
        gap.append((upopt-lowopt,t))
        assert left[t]<=right[t]<f.value(innerhi,t)<=f.value(outerhi,t)
        assert f.value(innerhi,t)-f.value(innerlo,t)>1
        q0=f.dollar_issue(unclassified,t)
        lo0=f.value(unclassified,t,q0)
        up0=f.value(net['inactive'],t,f.weighted_size(net['inactive'],t))
        assert 0<lo0<=up0
        grid.append([f.day(t),left[t],right[t],f.value(innerhi,t),f.value(outerhi,t),
                    n//100,lowopt,upopt,f.value(net['inactive'],t),f.value(net['active'],t),
                    q0//100,lo0,up0,*[f.value(policy[k],t)for k in limits],
                    *[f.value(net[h],t)for h in ('post','cover','early','shortfall')]])
    assert max(gap)[0]<F('.75') and len(grid)==94
    printrow('Max policy loss and date',max(gap)[0],f.day(max(gap)[1]))
    for j in (54,88,116,118,145,176,189):printrow(*grid[f.plausible.index(j)])
    save('frontier','date floor_R adverse_R favorable_R ceiling_R issue_R_USD guarantee_R opt_upper_R '
         'adverse_S favorable_S issue_free_USD guarantee_free opt_upper_free '
         'post_floor gross_floor slack50_floor post_case gross_case favorable_case adverse_last',grid)
    print('Verified all classifications, bounds, certificates and 94 start dates.')
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    checks()
