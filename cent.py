"""Split group payments into original loans and compute actual daily cent rounding."""
from paths import *
import json,sys
def actual(rec):
    rate=rec.get('surcharge',100)
    pay=[defaultdict(int)for a in loans]
    total=[0]*(reports[-1][0]+1)
    raw=total.copy()
    gross=total.copy()
    for (key,ids),row in zip(bundles(rec['policy']),rec['payments']):
        f=key[1]
        amounts=dict(row)
        amounts[f]-=len(ids)
        for i in ids:pay[i][f]=1
        k=0
        remaining=loans[ids[k]].v-1
        for t,s in sorted(amounts.items()):
            while s:
                if not remaining:
                    k+=1
                    remaining=loans[ids[k]].v-1
                v=min(s,remaining)
                pay[ids[k]][t]+=v
                s-=v
                remaining-=v
        assert k==len(ids)-1 and not remaining
    ties=0
    for i,a in enumerate(loans):
        assert pay[i][a.f]>=1 and sum(pay[i].values())==a.v
        t0=a.o;bal=a.v
        for t,v in sorted(pay[i].items()):
            for d in range(t0,t):
                z=bal*(a.r+rate*(a.fr and d>=receivership))
                ties+=z%3650000==1825000
                raw[d]+=z
                total[d]+=(z+1825000)//3650000
                gross[d]+=bal
            bal-=v
            t0=t
        assert bal==0 and t0==a.f
    ans=[]
    for d,x,z in reports:
        err=sum(total[:d])-z*100
        un=sum(raw[:d])-z*365000000
        ans.append((d,gross[d]-x*100,err,un))
    return ans,ties
