"""A fixed-spread repricing scenario, with two exact optimizations.
One unit of usable principal is 1/12 cent. Gross gains are scaled by 247.
"""
import sys
from fractions import Fraction as F
from funding import (K,D,read_case,actual,balances,orig,rate,stop,
                     plausible,day,read,index,face,eta,value,weighted_size)
from funding_verify import save
if not __debug__:raise SystemExit('Enable assertions.')
par={index(d):int(y)for d,y in read('par')}
assert list(par)==[*plausible,stop]and par[stop]==445
M=49400*K*12
N=247*D*K*12
def priced(path,clock):
    # Each interval of usable ranks has a constant profile of marginal savings.
    vals={d:tuple(int(x*12)for x in y)for d,y in path.items()}
    assert all(tuple(F(x,12) for x in y)==path[d]for d,y in vals.items())
    grid=sorted({0,M}|{x for y in vals.values()for x in y if 0<x<M})
    upper=grid[1:];width=[x-y for x,y in zip(upper,grid)]
    total=[0]*len(upper);best=[(0,stop)]*len(upper)
    dp=[0]*len(grid);answer={}
    for t,t2 in reversed(list(zip(plausible,(*plausible[1:],stop)))):
        # Cash cannot change between two successive business closes.
        assert all(vals[d]==vals[t]and rate(d)==rate(t)for d in range(t,t2))
        x,y,z=vals[t]
        days=t2-t
        cost=int(250*clock[t])*(stop-t)
        assert 250*clock[t]==int(250*clock[t])
        for i,q in enumerate(upper):
            w=rate(t)if q<=x else (566 if q<=y else (539 if q<=z else 0))
            total[i]+=247*days*w
            if total[i]-cost>=best[i][0]:best[i]=(total[i]-cost,t)
        starts=[d for v,d in best]
        assert starts==sorted(starts)
        optimum=sum(size*v for (v,d),size in zip(best,width))
        # Independent optimization by cumulative cash, including the option
        # of keeping the previous principal. Use a running suffix maximum.
        running=None
        for i in reversed(range(len(grid))):
            q=grid[i]
            fn=(rate(t)-566)*min(x,q)+27*min(y,q)+539*min(z,q)
            val=dp[i]+247*days*fn-cost*q
            running=val if running is None else max(running,val)
            dp[i]=running+cost*q
        assert dp[0]==optimum
        tranches={}
        for d,x0 in zip(starts,width):
            if d!=stop:tranches[d]=tranches.get(d,0)+x0
        cash=last=realized=0;issues=[]
        for d,e in zip(plausible,(*plausible[1:],stop)):
            if d<t:continue
            cash+=tranches.get(d,0)
            q=round(F(cash,12*494))*12*494
            x,y,z=vals[d]
            gross=(rate(d)-566)*min(x,q)+27*min(y,q)+539*min(z,q)
            realized+=247*(e-d)*gross-int(250*clock[d])*(stop-d)*(q-last)
            if q>last:issues.append((d,(q-last)//(12*494)*5))
            last=q
        assert 0<=optimum-realized<N//100000
        assert 0<=last<=M
        answer[t]=(F(optimum,N),F(realized,N),issues)
    return answer
def run():
    lower=orig();witness=actual(balances(read_case('envelope')[0]))
    clock={t:F(889,2)+par[t]-par[stop] for t in plausible}
    low=priced(lower,clock);hi=priced(witness,clock)
    out=[];tr=[];gaps=[];one={};full={};bad={}
    for t in plausible:
        n=weighted_size(lower,t,b=clock[t])
        face_5=round(n/500)*500
        one[t]=value(lower,t,face_5,b=clock[t])
        actual_upper=value(witness,t,weighted_size(witness,t,b=clock[t]),b=clock[t])
        full[t]=value(lower,t,b=clock[t]);bad[t]=value(witness,t,b=clock[t])
        chosen=low[t][1];upper=hi[t][0]
        assert chosen<=low[t][0]<=upper and one[t]<=actual_upper<=upper
        gaps.append((upper-chosen,t))
        out.append([day(t),par[t],clock[t],full[t],bad[t],face_5//100,one[t],actual_upper,
                    chosen,upper,len(low[t][2]),chosen-actual_upper])
        tr.extend([day(t),day(d),n0]for d,n0 in low[t][2])
        if t in (54,55,56,88,116,118,145,176,189):
            print(day(t),*(s if type(s)is not F else format(s,'.8f')for s in out[-1][1:]),low[t][2])
    assert max(gaps)[0]<F('.76018') and str(day(max(gaps)[1]))=='2023-05-05'
    cutoff=index('2023-07-19')
    assert min(v for t,v in full.items()if t<=cutoff)>F('1.1539')
    assert max(v for t,v in bad.items()if t>cutoff)<F('-4.2420')
    good=actual(balances(read_case('ceiling')[0]))
    assert min(value(good,t,b=clock[t])for t in plausible)>F('2.62')
    assert sum(r[-1]>0 for r in out)==22 and sum(r[-2]>1 for r in out)==2
    assert low[54][2]==[(56,45799257760)] and low[54][1]>F('351.0865')
    assert hi[54][0]<F('351.8224') and out[0][7]<F('329.6686')
    print('Worst difference',day(max(gaps)[1]),format(max(gaps)[0],'.8f'))
    print('Guaranteed start dates',sum(x>0 for x in full.values()),'last',max(day(d)for d in full if full[d]>0))
    print('First adverse date',min(day(d)for d in bad if bad[d]<0))
    print('Most separate draws',max(len(y[2])for y in low.values()))
    print('Strict improvement over best immediate single issue',sum(r[-1]>0 for r in out))
    save('repriced','start par_bp assumed_coupon_bp full_floor full_adverse instant_face_USD instant_floor instant_opt_upper staged_floor staged_upper tranches staged_minus_instant_upper',out)
    save('draws','start date face_USD',tr)
    print('Cash ranks and backwards optimization agree for every start on both schedules.')
if __name__=='__main__':run()
