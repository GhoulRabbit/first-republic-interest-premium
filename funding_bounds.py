"""Loan classification, incomplete expense totals and valuation certificates.
All comparisons use exact integers or rational numbers. Values in millions
except where K converts balances to cents.
"""
from funding import *
from benchmark import (lines, bearn, dstock,davg,dinterest, amount, wr,
                       universe, bridge, primary, ordinary_days, reports,week)
from maturity import due
from accounting import nominal, first
from quantity import charged,cap

def m(v):return F(v,K)
def ceiling_path():
    # Minimum ordinary amount in the June 15-day column.
    x=sum(a.v if jun<firstfree[j] else 1 for j,a in enumerate(ordinary)
          if a.t<=jun<a.f and due[a.book,a.row]-jun<=15)
    assert x==245415680029
    u=46694*K+K//2-x
    return {d:(maxR if d<jun else u,face,face) for d in range(start,stop)}
def checking_data():
    assert sum(1 for d in range(54,190) if business(d))==94
    assert [rate(d) for d in range(54,190)]==[600]*2+[625]*84+[650]*50
    assert two[439].o==6 and two[466].o==27
    assert all(a.f==266 for a in two.values())
    assert window['R']==(43,190,60900*K)
    assert all(a.t<53 or a.t>190 or a.unit!=next(z.unit for z in ordinary if z.code()=='2023_q2-678')
               for a in ordinary)
    assert max((firstfree[j]for j,a in enumerate(ordinary)if a.code()=='2023_q2-678'))>=51
    assert not business(51) and not business(52)
    assert first()[0]>49418
    assert stamps[55]==(228217,192066) and (7*192066.5-3*228216.5)==4*164954
    # A public lower bound for F at the end of August. H on Aug 31
    # cannot exceed Wednesday's H plus new non-transferred advances.
    main=next(x for d,x,_ in week if d==aug-1)
    additions=sum(a.v for a in loans if a.o==aug and not a.fr)
    ending=next(x for d,x,_ in reports if d==aug)
    assert 100*(ending-500)-(main*K+K//2)-additions==132747955*K//10000
    assert all(day(t).weekday()==2 for t,_,_ in lines)
    l,h=ordinary_bounds(jun)
    assert (l,h)==(344785682556,431701882500)
    # June amount assigned to the within-15-day column.
    small=F(157373-109128-1)-m(h)
    big=F(157373-109128+1)-m(l)
    assert small>43926 and big<44800
    assert stamps[202][0]-stamps[216][0]+1==23627
    assert sep<end['S']<216 and end['R']<sep
    late=F('70607.5')-23627
    assert late>big
    # With only V in the past-due column, interest from March 27 alone
    # already exceeds the 2023 expense comparison. V >= C - 59,166
    # from June 30 onward, even if June C is as high as June 28.
    assert stamps[111][0]==168293
    S_other=F('168293.5')-F('109127.5')
    vmin=0
    for t in range(18,266):
        if t<=jun:v=F('109127.5')
        else:
            e=t//7*7+6
            v=max(0,stamps[e][0]-F(1,2)-S_other)
            if t<=sep:v=max(v,late)
            if t>=215:v=max(v,stamps[e][0]-F(1,2)-F('11276.5'))
        vmin+=v*rate(t)
    vmin/=D
    assert vmin>expenses['V']
    # September 15: one aggregate seven-day interval.
    assert stamps[188]==(133369,133706) and stamps[195]==(85005,92371)
    assert [j for j in range(7)if business(189+j)]==[0,1,4,5,6]
    # 5*x_Fri <= 6(C0-C7) - (7m-7C7) = 6C0+C7-7m.
    fri=(6*F('133369.5')+F('85005.5')-7*F('92370.5'))/5
    assert fri==F('47725.8')
    # Principal payable by First Republic on that day in the R assignment.
    ru=m(ceiling_path()[jun][0])
    fr=ru+m(MID-minF)
    assert fr < 46727
    return small,big,late,vmin,fri,fr

def income_limits():
    x,details=charged();u=cap()
    assert F('75.0747')<x<u<F('75.1459')
    assert details[2]>13760 and details[3]>=F('13538.3995')
    assert x*36500>0 and nominal()[0]>F('915.76')
    assert bearn[1]==1343 and bearn[11]==4827
    # Price each short bridge advance from origination to final payment.
    short={c:sum(F(z.v*sum(wr[t]['P']for t in range(z.t,z.f)),K*D)
                 for z in universe if bridge.get((z.book,z.row))==c and z.f!=end[c])
           for c in 'SV'}
    sf=F(amount(False)[1],K*D)
    ny=F(amount(True)[0],K*D)
    assert sf<F('617.948920') and ny>F('16.433')
    v_pre=F(126500*3*500,D)
    y=F('4826.5')-sf-short['V']-expenses['V']-v_pre-F(60900*500,D)
    assert y>F('945.2129')
    # On S, raise every charged rate to 650. The greatest overstatement
    # is the full face times the sum of the daily differences.
    US=F('1343.5')-ny-short['S']-F(2*53600*475,D)
    smax=(US+F(53600*sum(650-rate(t)for t in range(10,215)),D))/F('6.5')
    # R after May 1 has interest y or more, of which at most the last
    # 50 days at face can have rates above 625 bp.
    rmin=(y-F(60900*50*25,D))/F('6.25')
    cushion=(rmin+x-smax)*F('6.25')
    # Minimum settlement carried into First Republic on April 30.
    baseV=F(60900*10*500,D)
    bF=F(26*466,D)*m(two[466].v)+F(47*439,D)*(details[1]-m(two[466].v))
    bmin=baseV+bF
    # Ceiling on combined surcharge using I_R + I_F >=
    # 6.50(P_R+P_F) - .84*P_F - loss from rate discounts.
    lossR=F(60900*sum(650-rate(t)for t in range(54,190)),D)
    lossF=F(5723*27*213,D)
    r1min=first()[0]*500/D
    frmax=(expenses['R']-bmin-r1min+lossR+lossF+F('.84')*u)/F('6.5')
    majority=(nominal()[0]/2-smax-frmax)*F('6.5')
    assert majority>0 and cushion>0 and rmin+x>smax
    # The First Republic annual weighted control from the shadow identity
    # loses at most one May close and the post-September 14 tail.
    lowerF=(details[0]-600*m(total)-650*(15*m(MID)+61*F('11276.5')))/D
    assert lowerF>318
    assert y+lowerF>full_weight(108147*K)
    assert y+lowerF+v_pre>full_weight(104932*K)
    assert y+lowerF-50>full_weight(111038*K)
    return dict(s_max=smax,r_min=rmin,FR_min=rmin+x,omitted_V=cushion,prior_FR=bmin,
                FR_max=frmax,omitted_FR=majority,Vfloor=nominal()[0]-smax-frmax,
                uncovered_prior=bmin-majority,sf_face=sf,ny_base=ny,v_short=short['V'],
                s_short=short['S'],y=y,lowerF=lowerF,shadow=details[0],
                lossR=lossR,lossF=lossF,R1=r1min,
                gross=full_weight(104932*K),recognition=full_weight(108147*K),
                relaxed=full_weight(111038*K))
def clearance(obj,near,ans):
    """Minimum slack in every altered balance, average and income,
    expressed in cents after conversion from sums to averages."""
    x=balances(obj);box=[]
    def band(v,z):box.append(K//2-abs(v-z*K))
    for d,level,mean in lines:
        band(ans['calendar'][d],level)
        band(F(sum(ans['calendar'][d-6:d+1]),7),mean)
    normal,_=ordinary_days(Path('ledgers/ordinary.json'))
    moved=lambda d:sum(x[k].get(d,0) for k in 'SVR'if k!='R' or d>=53)
    for j,h in enumerate(dates[:3]):
        band(moved(h)+sum(normal[i,h]for i in range(1,13)),dstock[j])
        band(ans['avgs'][j][0]*K,davg[j])
        band(sum(x[k].get(h,0)for k in 'SVR'if j!=1 or k not in near),(180100,109128,70608)[j])
    sub={int(j):v for j,v in json.loads(Path('ledgers/ordinary.json').read_bytes()).items()}
    a15=sum(sum(v for t,v in sub.get(j,[(a.f,a.v)]) if t>jun)
            for j,a in enumerate(ordinary) if a.t<=jun<a.f and due[a.book,a.row]-jun<=15)
    band(a15+sum(x[c][jun] for c in near),46694)
    for j,h in enumerate(ans['Y']):band(h*K,dinterest[j])
    for i in (2,12): band(F(ans['yearly'][i-1],D),bearn[i-1])
    return min(box)

def check_extrema(lower,upper,limit):
    """Verify every usable amount, all suffixes and both idle-yield endpoints.
    The same method applies in both directions. Fractional cents in a formula
    are deliberate relaxations."""
    grid=sorted({0,face}|{v for p in (lower,upper)for z in p.values()for v in z if 0<v<face})
    g=[[0,0,0]for _ in grid]
    record=(0,0,0)
    for d in reversed(range(start,stop)):
        for i,q in enumerate(grid):
            for j,w in enumerate((rate(d)-566,27,539)):
                g[i][j]+=w*(min(q,upper[d][j])-min(q,lower[d][j]))
        if business(d):
            assert all(v>=0 for a in g for v in a)
            # The last term has nonnegative cumulative difference, hence
            # zero idle return maximizes the discrepancy for each amount.
            record=max(record,max((F(sum(v),D*K),d,x) for x,v in zip(grid,g)))
    assert record[0]<F(limit)
    return len(grid),record

def all_dates_capacity(bad):
    # All available-cash ratios from .81 to 1. Even a full $14bn issue
    # backed by 81% of face has enough proceeds to cover minF.
    assert F(81,100)*14000*K>=minF
    earning=566*minF-27*low
    threshold=F(earning,price*K)
    assert 14000<threshold<15000
    z=bad[189]
    limit=(84*z[0]+27*z[1]+539*z[2])/(price*K)
    assert limit<15000 and z[2]<15000*K
    a_min=(price*face-(84*z[0]+27*z[1]+539*z[2]))/(face*eta-z[2])
    a_max=(price*face-earning)/(face*eta-minF)
    assert 417<a_min<a_max<420
    return threshold,limit,a_min,a_max
if __name__=='__main__':
    print('Classes',*(float(x) for x in checking_data()))
    print('Income')
    for k,v in income_limits().items():print(k,float(v))
    for k in ('ceiling','envelope','active','inactive'):
        from expanded import recheck
        obj,h=read_case(k);z=recheck(obj,near=h)
        print(k,'slack',float(clearance(obj,h,z)))
