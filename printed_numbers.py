"""Compare numerical claims in the TeX manuscript with exact account values.

Run after the tables are rebuilt. In particular, closing principal is checked
by loan, before aggregation or pricing. The tests cover selected quantitative
claims in the text as well as the table checks in the main replay.
"""
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
import csv
import funding as f
from funding_audit import K as K12, end, read
from funding_bounds import (all_dates_capacity, income_limits, checking_data,
                            check_extrema, ceiling_path)
from policy_audit import amounts
from accounting import nominal, diagnostic
from quantity import charged, cap

if not __debug__:
    raise SystemExit('Enable assertions.')

def tex(name):
    s = Path(name+'.tex').read_text(encoding='utf8')
    return ' '.join(s.replace('{,}', ',').split())

def records(name):
    with Path(name+'.csv').open(encoding='utf8',newline='') as source:
        return list(csv.DictReader(source))

checks = Counter()

def match(section, token):
    assert token in tex(section), (section,token)
    checks[section] += 1

def rounded(section, value, digits):
    match(section,format(F(value),',.'+str(digits)+'f'))

def directed(section, value, shown, lower=True):
    # An outward endpoint is correct to within its last displayed unit.
    d = F(value)-F(shown)
    if not lower:
        d = -d
    assert 0 <= d < F(1,10**len(shown.split('.')[1])), (section,value,shown)
    rounded(section,F(shown),len(shown.split('.')[1]))

def capacity():
    # The audit code works in 1/12 cent. Rebuild each Sept 14 balance
    # from principal due strictly after this date, independently of f.balances.
    r,plus,minus = (F(x,K12) for x in amounts('shortfall')[end-1])
    obj, assignment = f.read_case('shortfall')
    assert assignment == 'R'
    b = f.balances(obj)
    assert [r,minus,plus] == [F(b[key][f.stop-1],f.K) for key in ('R',439,466)]
    assert r*f.K == 1 and minus < 5723
    z = r+minus+plus
    w = 650*r+539*minus+566*plus
    m = F('11275.5')
    floor = 566*m-27*5723
    bstar = F('444.5')
    base, adverse = floor/bstar, w/bstar
    nec = (50000*bstar-w)/(49400-z)
    suf = (50000*bstar-floor)/(49400-m)
    assert (base,adverse,nec,suf) == all_dates_capacity(f.actual(b))
    assert 14000 < base < adverse < 15000
    assert F('417.05') < nec < suf < F('419.62')
    theorem = tex('frontier').split(r'\label{thm:size}')[1].split(r'\end{proof}')[0]
    for prefix,v,n in [
        ('R=',r,8),('H^-=',minus,8),('H^+=',plus,8),
        ('Z&=R+H^-+H^+=',z,8),('W_*&=650R+539H^-+566H^+=',w,8),
        ('W/444.5=',base,6),('W_*/444.5=',adverse,6),
        (r'49,400-Z} \simeq',nec,6),(r'49,400-11,275.5} \simeq',suf,6)]:
        token = prefix+format(v,f',.{n}f')
        assert token in theorem,token
        checks['frontier'] += 1
    assert '417.05 and 419.62' in theorem
    rounded('frontier',(floor-14000*bstar)*10**6/f.D,0)
    print('September 14 principal in cents, R H- H+',*(int(v*f.K) for v in (r,minus,plus)))
    print('Total and rate-weighted sum in manuscript units',format(z,'.8f'),format(w,'.8f'))
    print('Base and adverse face, necessary and sufficient bp',*(format(x,'.10f') for x in (base,adverse,nec,suf)))

def classifications():
    small,big,late,interest,friday,fr=checking_data()
    for x,d in ((small,6),(big,8),(late,1),(friday,1),(fr,8),
                (F(ceiling_path()[f.jun][0],f.K),8)):
        rounded('financing',x,d)
    directed('expenses',interest,'3330.3969')
    x=income_limits()
    for key in ('sf_face','ny_base','v_short','s_short'):
        rounded('expenses',x[key],6)
    for k,v,below in [('y','945.2129',True), ('r_min','147.8970',True),
                      ('s_max','207.4913',False),('omitted_V','96.7535',True),
                      ('prior_FR','142.2648',True),('FR_max','241.8510',False),
                      ('Vfloor','466.4217',True),('uncovered_prior','86.76',False),
                      ('lowerF','318.0101',True),('FR_min','222.97',True)]:
        directed('expenses',x[k],v,below)
    rounded('expenses',x['omitted_FR'],4)
    rounded('expenses',x['shadow'],2)
    rounded('expenses',F(126500*3*500,f.D),6)
    for code in ('R','V'):
        rounded('expenses',f.expenses[code],6)
    row={r['case']:r for r in read('witnesses')}
    for k in ('post_V','post_FR'):
        rounded('expenses',row['may1_100'][k],4)
    rounded('expenses',100*F(row['may1_100']['P_V'])/F(row['may1_100']['P_all']),2)
    rounded('financing',F(row['active']['Jun_R'])/1000,3)
    rounded('financing',row['inactive']['Jun_R'],1)
    gain=lambda tag:F(row[tag]['gain_May2'])
    rounded('financing',gain('active')-gain('inactive'),3)
    for name in ('early_R','late_R'):
        rounded('disclosures',gain(name),4)
    rounded('disclosures',gain('late_R')-gain('early_R'),6)
    levels={(r['criterion'],int(r['count'])):r for r in read('disclosure')}
    for crit,n in [('calibrated',0),('calibrated',1),('calibrated',2),('universal',2)]:
        rounded('disclosures',levels[crit,n]['residual_width_USD_m'],3)
    assert levels['calibrated',2]['dates']=='2023-06-01 2023-07-03'
    assert levels['universal',2]['dates']=='2023-05-26 2023-07-03'

def sizes():
    rows=read('frontier')
    r=rows[0]
    assert r['date']=='2023-05-02'
    for k in ('issue_R_USD','issue_free_USD'):
        rounded('frontier',r[k],0)
    for k,v,below in [('guarantee_R','176.9878',True),('adverse_R','142.2750',False),
                      ('guarantee_free','55.8425',True),('opt_upper_free','62.8093',False)]:
        directed('frontier',F(r[k]),v,below)
    for k,v,below in [('floor_R','141.43',True),('adverse_R','142.28',False),
                      ('guarantee_R','176.98',True)]:
        directed('paper',F(r[k]),v,below)
    directed('frontier',F(r['guarantee_R'])-F(r['opt_upper_free']),'114.17')
    directed('paper',F(r['guarantee_R'])-F(r['adverse_R']),'34.7')
    rounded('paper',F(r['issue_R_USD'])/10**9,2)
    rounded('frontier',max(F(x['opt_upper_R'])-F(x['guarantee_R']) for x in rows),6)
    for k,last,shown in [('post_floor','2023-07-07','1.2608'),
                          ('gross_floor','2023-07-21','1.6802'),
                          ('slack50_floor','2023-06-23','3.4120')]:
        directed('expenses',min(F(x[k])for x in rows if x['date']<=last),shown)
    lo=f.orig()
    path=lambda tag:f.actual(f.balances(f.read_case(tag)[0]))
    e,t=path('envelope'),path('ceiling')
    for a,b,gap in [(lo,e,'.8572'),(t,ceiling_path(),'.7842')]:
        count,(diff,day,q)=check_extrema(a,b,gap)
        rounded('frontier',diff,8)
    v=f.curve(lo,qratio=F('0.987'))
    directed('frontier',min(x for d,x in v.items() if d<=116),'0.4229')
    v=f.curve(e,qratio=1)
    directed('frontier',max(x for d,x in v.items() if d>=118),'-1.7714',False)
    now=f.value(t,f.start)
    less=f.value(t,f.start,int(r['issue_R_USD'])*100)
    for value in (now,less,now-less):
        rounded('decisions',value,3)
    regrets=read('regret')
    rr=regrets[0]
    rounded('decisions',rr['chosen_face_USD'],0)
    rounded('paper',F(rr['chosen_face_USD'])/10**9,2)
    for k in ('lower_m','excess_upper_m','short_upper_m'):
        rounded('decisions',rr[k],8)
    rounded('decisions',max(F(x['upper_m'])-F(x['lower_m'])for x in regrets),8)
    assert f.value(lo,f.start,int(rr['chosen_face_USD'])*100)>F('157.95')
    prices=read('repriced')
    rounded('repricing',max(F(x['staged_upper'])-F(x['staged_floor'])for x in prices),8)
    for k,v,below in [('instant_opt_upper','329.6686',False),
                      ('staged_floor','351.0865',True),('staged_upper','351.8224',False)]:
        directed('repricing',F(prices[0][k]),v,below)
    rounded('repricing',read('draws')[0]['face_USD'],0)
    for i in (0,2,-1):
        rounded('repricing',F(read('par')[i]['par_5y_bp'])/100,2)

def earlier():
    rows=records('data/loans')
    assert len(rows)==9812
    rounded('paper',F(sum(int(r['principal_cents'])for r in rows),100),2)
    fr=[r for r in rows if r['first_republic']=='1'and r['final']>'2023-05-01']
    assert len(fr)==2
    principal=F(sum(int(r['principal_cents'])for r in fr),100)
    rounded('paper',principal,2)
    rounded('paper',principal*213/(36500*10**6),2)
    lo,hi=nominal()
    directed('paper',lo,'915.76')
    directed('paper',hi,'916.09',False)
    v,detail=charged()
    for x,d in zip(detail,(2,4,1,4,2),strict=True):
        rounded('paper',x,d)
    for x in (v,cap()):
        rounded('paper',x,7)
    reported,inc,y=diagnostic()
    for x in reported[:3]:
        for value,d in zip(x,(3,5,5)):
            rounded('paper',value,d)
    for x,v,below in zip((*inc,*y),('1439.4521','1439.4586','25.7264','25.7316'),
                          (True,False,True,False),strict=True):
        directed('paper',x,v,below)
    cases={r['case']:r for r in records('cases')}
    for name in ('may1_99','may1_100','may1_101','may2_104'):
        r=cases[name]
        rounded('paper',r['F_m'],4)
        for k in ('error_stock_cent','error_interest_cent'):
            rounded('paper',F(r[k])/100,2)
    for name in ('valley_earlier','valley_later'):
        r=cases[name]
        for k in ('S_m','V_m','R_m','F_m','FR_m','sum_m'):
            rounded('paper',r[k],4)
        rounded('paper',100*F(r['V_m'])/F(r['sum_m']),2)

def controls():
    from march import march
    from accounting import first
    from clocktest import needed,lag_bounds
    from support import results
    h=records('data/h41')
    loans=records('data/loans')
    reports=records('data/reports')
    assert len(h)==105 and len(reports)==26 and len(loans)==9812
    m=next(r for r in h if r['wednesday']=='2023-05-31')
    a=F(m['close_millions'])*10**6
    b=F(reports[3]['balance_usd'])
    rounded('paper',a/10**9,3)
    rounded('paper',b/10**9,6)
    for v in (b-a-500500,b-a+500500):
        rounded('paper',v,0)
    rounded('paper',reports[-1]['accrual_usd'],0)
    rounded('paper',int(reports[0]['balance_usd'])-500,0)
    rounded('paper',F(reports[1]['balance_usd'])/10**6,3)
    rounded('paper',7*sum(int(r['average_millions'])for r in h[:3]),0)
    for d,p in [('03-30',3),('03-31',6),('07-28',2),('07-31',3),('08-02',3)]:
        cents=sum(int(r['principal_cents'])for r in loans if r['advance']=='2023-'+d)
        rounded('paper',F(cents,f.K),p)
    for label,r in zip(['Mar 31','Jun 30','Sep 30'],records('data/quarterly'),strict=True):
        keys=('BTFP_close','BTFP_avg','DW_close','DW_avg','DW_ytd')
        match('paper',label+' & '+' & '.join(format(int(r[k]),',d')for k in keys))
    for k in ('DW_interest','BTFP_interest'):
        rounded('paper',records('data/annual')[-1][k],0)
    center,width,edge,limits=march()
    for z in (center,width,edge):
        rounded('paper',z,0)
    for case,(lower,upper)in limits.items():
        phrase=' & '.join('Sunday'if c=='S'else 'Monday'for c in case)
        phrase+=' &'+format(F((lower*1000).__floor__(),1000),'.3f')
        phrase+=' &'+format(F((upper*1000).__ceil__(),1000),'.3f')
        match('paper',phrase)
    l,r=lag_bounds()
    rounded('paper',first()[0],8)
    for i,labels in [(1,['3837.1508','3837.3453','3835.4823','3835.9914']),
                     (2,['5876.4674','5877.2166','5874.7989','5875.8626'])]:
        x,y=needed(i)
        for j,(n,text)in enumerate(zip((x,y,x-r,y-l),labels)):
            directed('paper',n,text,j%2==0)
    for name,value,tolerance,exits in results():
        # The source reports downward-rounded lower margins.
        x=F(value)
        rounded('paper',F((x*10**6).__floor__(),10**6),6)
        rounded('paper',exits,0)

if __name__=='__main__':
    capacity()
    classifications()
    sizes()
    earlier()
    controls()
    print('Manuscript comparisons',sum(checks.values()),dict(sorted(checks.items())))
