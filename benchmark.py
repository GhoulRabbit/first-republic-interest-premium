"""Independent, dated exposure controls for additional public accounts."""
from window import *
dates=[index('2023-'+s) for s in ('03-31','06-30','09-30','12-31')]
davg=(65250,134664,131643)
dstock=(250446,157373,74777,3473)
dinterest=(778,3836,5875,6284)
bavg=(43538,87691,102050)
bf_acct=(0,13761,11276)
bopen=(120,1069,36,19,138,510,542,89,107,709,630,1307)
bend=(144,122,138,12,474,313,95,277,318,48,477,1055)
bearn=(11,1343,10,1,8,16,13,8,5,24,18,4827)
tfpstock=(6162,8673,2259,2221,10915,9919,8924,7864,6236,8411,13485,44110)
tfpincome=(135,209,71,47,222,220,187,230,190,292,412,1912)
def ordinary_days(path):
    cash(path)
    sub={int(j):row for j,row in json.loads(path.read_bytes()).items()}
    co=defaultdict(int);cy=defaultdict(int)
    for j,a in enumerate(ordinary):
        for t,v in sub.get(j,[[min(stop,a.f),a.v]]):
            for d in range(max(a.t,begin),min(t,finish+1)):
                co[a.district,d]+=v
                cy[a.district,d]+=v*wr[d][a.c]
    for i in range(1,13):
        assert abs(co[i,begin]-bopen[i-1]*K)<=K//2
        assert abs(co[i,finish]-bend[i-1]*K)<=K//2
        if i not in (2,12):
            assert abs(sum(cy[i,d] for d in range(begin,finish))-bearn[i-1]*10**6*U)<=U*500000
    # All bridge draws that are fully extinguished before the two closures.
    for u in universe:
        if (u.book,u.row) in bridge and u.f not in (end['S'],end['V']):
            for d in range(u.t,u.f):
                co[u.district,d]+=u.v
                cy[u.district,d]+=u.v*wr[d][u.c]
    return co,cy

