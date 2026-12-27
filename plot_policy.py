"""The graph samples only exact breakpoints or display endpoints."""
from pathlib import Path
from fractions import Fraction as F
from funding import K,eta,face,read_case,actual,balances,weighted_size,value
import sys
if not __debug__:raise SystemExit('Enable assertions.')
def plot():
    parts=[]
    a,b=(actual(balances(read_case(k)[0]))for k in ('envelope','ceiling'))
    def draw(path,ax,loss):
        mx=value(path,54,weighted_size(path,54))
        xs=sorted({F(ax*1000*K),F(face)}|{F(v,eta) for t in path for v in path[t]
                                                 if ax*1000*K*eta<v<face*eta})
        def pair(n):
            y=value(path,54,n)
            return '({:.6f},{:.6f})'.format(n/(1000*K),mx-y if loss else y)
        return ' '.join(map(pair,xs))
    for tag,p in [('E',a),('T',b)]:
        for low,loss,suffix in [(0,False,'Gain'),(36,True,'Loss')]:
            parts.append(r'\def\curve'+tag+suffix+'{'+draw(p,low,loss)+'}')
    z=('\n'.join(parts)+'\n').encode()
    f=Path('funding/policies.tex')
    if '--write'in sys.argv:f.write_bytes(z)
    else:assert f.read_bytes()==z
    print('Verified figure for two schedules at all displayed size breakpoints.')
if __name__=='__main__':plot()
