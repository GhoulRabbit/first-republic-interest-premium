"""Two certified calendars with identical daily aggregates."""
from expanded import *
from slots import assign,obstruction
from copy import deepcopy

def shift(base,later):
    rec=deepcopy(base)
    loans2=rec['payments'][-2:]
    x,y=[Counter(dict(z)) for z in loans2]
    pre=receivership
    saved=[Counter({d:z for d,z in f.items() if d<=pre}) for f in (x,y)]
    for a,b in [(pre+1,dates[1]),(dates[1]+1,settled)]:
        ds=[d for d in range(a,b+1) if business(d)]
        supply=[x[d]+y[d] for d in ds]
        mass=[];windows=[]
        for j,(c,f) in enumerate(zip('VR',(x,y))):
            due=end[c]
            amt=sum(f[d] for d in ds)
            if due<=b:
                assert f[due]>0
                supply[ds.index(due)]-=1;amt-=1;saved[j][due]=1
            mass.append(amt);windows.append((0,ds.index(min(due,b))))
        assert obstruction(windows) is None
        orders=assign(windows,mass,supply,[1,0] if later else [0,1])
        for j,row in enumerate(orders):
            for p,v in row.items():saved[j][ds[p]]+=v
    assert x+y==saved[0]+saved[1]
    for j,f in enumerate(saved):
        loans2[j][:]=[[d,z] for d,z in sorted(f.items())]
    assert rec['payments'][:-2]==base['payments'][:-2]
    return rec
def compare(rec,folder,strict=True):
    both=[]
    for later in (True,False):
        v=shift(rec,later)
        both.append(recheck(v,folder))
    for k in both[0]:
        if k!='fee':assert both[0][k]==both[1][k],k
    for k in ('S','F','total'):
        assert both[0]['fee'][k]==both[1]['fee'][k]
    if strict:
        a,b=[out['fee'] for out in both]
        assert 2*a['V']>a['total']>2*b['V']
        assert a['FR']<a['S']<b['FR']
    return both
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    for p in map(Path,sys.argv[1:]):
        for out in compare(json.loads(p.read_bytes()),p.parent,False):
            v=out['fee']
            print(p.name,*(f'{k}={v[k]/1000000:.5f}' for k in ['S','V','R','F','FR','total']),
                  f"share={100*v['V']/v['total']:.5f}%",flush=True)
