"""Optional independent small extensive forms. No envelope in the optimization.
One variable per history ending in a quote. An adversary can stop each loan,
or continue it at either service endpoint and post any next rate or no rate.
The auxiliary binary variables restrict a deterministic policy to one issue.
"""
from itertools import product
import numpy as np
from scipy.optimize import milp,Bounds,LinearConstraint
from scipy.sparse import coo_matrix
import scipy
from sequential import game,single,value

def brute(ds,hi,lo,mn,d,one):
    # Variable 0: required initial allowance. Each other variable is
    # the increment (not the balance) at a particular information set.
    count=1;rs=[];cs=[];vs=[];rhs=[];binary=[];leaves=0
    def row(entries,upper):
        for col,val in entries:
            rs.append(len(rhs));cs.append(col);vs.append(val)
        rhs.append(upper)
    def walk(i,costs,draws,flags):
        nonlocal count,leaves
        for p in [None,*range(mn,hi+1)]:
            a=costs.copy();b=draws.copy();q=flags.copy()
            if p is not None:
                x=count;count+=1;b.append(x);a.append(-p*sum(ds[i:]))
                if one:
                    q.append(count);binary.append(count);count+=1
                    row([(x,1),(q[-1],-1)],0)
                row([(h,1)for h in (q if one else b)],1)
            for w in (None,lo,hi):
                gain=[z+(0 if w is None else w*ds[i])for z in a]
                if w is None or i+1==len(ds):
                    leaves+=1
                    target=max(0,max(gain,default=0)-d)
                    row([(0,-1),*((z,-v)for z,v in zip(b,gain))],-target)
                else:walk(i+1,gain,b,q)
    walk(0,[],[],[])
    A=coo_matrix((vs,(rs,cs)),shape=(len(rhs),count)).tocsc()
    integer=np.zeros(count);integer[binary]=1
    cap=np.ones(count);cap[0]=np.inf
    c=np.zeros(count);c[0]=1
    ans=milp(c,integrality=integer,bounds=Bounds(0,cap),
             constraints=LinearConstraint(A,-np.inf,np.array(rhs)),
             options=dict(mip_rel_gap=0))
    assert ans.success
    return ans.fun,leaves,count
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    print('SciPy',scipy.__version__,'NumPy',np.__version__)
    cases=[([1],5,2,1),([2,1],6,3,2),([1,2,1],4,2,1),
           ([3,1,2],5,0,2),([1,1,1],5,4,3),([1,3,2],5,1,4)]
    runs=0
    for (ds,hi,lo,mn),d in product(cases,(0,1,3)):
        g=game(ds,hi,lo,mn,d,usable=1,denom=1,check=True)
        answer=[value(g[0].reserve,0),single(g,True)[0][0]]
        for j,v in enumerate(answer):
            got,n,var=brute(ds,hi,lo,mn,d,j)
            assert abs(got-float(v))<1e-7,(ds,d,j,got,v)
            print(ds,hi,lo,mn,d,j,n,var,v,format(got,'.8f'),flush=True)
            runs+=1
    print(runs,'extensive forms matched.')
