"""Independent exposure accounting, dated-information controls, table checks."""
import csv
from fractions import Fraction as F
from pathlib import Path
from datetime import date
from funding import (face,K,D,stop,day,eta,read_case,balances,plausible,
                     read,orig,rate,actual)
if not __debug__:raise SystemExit('Enable assertions.')
def load(name):
    with Path('funding',name+'.csv').open(newline='',encoding='utf8')as f:
        return list(csv.DictReader(f))
def inside(s,v):
    a,b=map(F,s.split('--'))
    assert a<=v[0]<=v[1]<=b and v[0]-a<F(1,100) and b-v[1]<F(1,100)
def run():
    tex=Path('sequential.tex').read_text(encoding='utf8')
    def lines(k):
        table=tex.split(r'\midrule')[k].split(r'\bottomrule')[0]
        return [t.replace(',','').replace(' ','').replace('\\','').split('&')
                for t in table.strip().splitlines()]
    for v,r in zip(lines(1),load('causal_bounds')[:6],strict=True):
        assert int(v[0])==int(r['extra_bpdays'])
        for k,a in zip(['downside','regret','one_downside','one_regret'],v[1:]):
            assert abs(F(r[k])-F(a))<F(1,200)
    ps=read('first_par')+read('par')
    assert len(ps)==96 and ps[0]==['2023-05-01','364']
    assert '364, 346,' in tex and '337 and 329' in tex
    assert [int(y)for t,y in ps[:4]]==[364,346,337,329]
    lookup={d:i for i,d in enumerate(plausible)}
    prices=dict(zip(plausible,ps[:-2],strict=True))
    for t,(u,b)in prices.items():
        assert date.fromisoformat(u)<day(t)
        assert max(d for d,b in ps if d<str(day(t)))==u
    E=balances(read_case('envelope')[0])
    for t in range(plausible[0],plausible[0]+4):
        assert E['R'][t]+E[439][t]+E[466][t]>=face*eta
    for v,r in zip(lines(2),load('causal'),strict=True):
        premium=int(v[0])
        assert premium==int(r['spread_bp'])
        assert abs(F(r['face'])/1000-F(v[1]))<F(1,200)
        for box,k,j in zip(v[2:],['lower_R','one_lower_R','forecast_low_R'],
                         ['witness_R','one_witness_R','forecast_high_R']):
            inside(box,[F(r[k]),F(r[j])])
        trades=[o for o in load('causal_orders')if int(o['spread_bp'])==premium]
        assert len(trades)==4
        path=orig()
        for key in ['witness_R','lower_R']:
            accrued=balance=financing=0
            for t,e in zip(plausible,(*plausible[1:],stop)):
                if lookup[t]<4:
                    trade=trades[lookup[t]]
                    u,b=prices[t]
                    assert trade['date']==str(day(t))
                    assert int(trade['rate_bp'])==int(b)+premium
                    advance=int(trade['rounded_face_dollars'])*100
                    balance+=advance*eta
                    financing+=advance*(int(b)+premium)
                for dt in range(t,e):
                    if key=='witness_R':
                        amounts=[E['R'][dt],E[466][dt],E[439][dt]]
                    else:
                        x,y,z=path[dt]
                        amounts=[x,y-x,z-y]
                    rest=balance
                    for principal,p in zip(amounts,[rate(dt),566,539]):
                        used=min(principal,rest)
                        accrued+=p*used
                        rest-=used
                    accrued-=financing
            assert abs(F(accrued,D*K)-F(r[key]))<F(1,10**6)
        assert F(r['lower_R'])>F(r['lower_all'])>0
        assert F(r['witness_R'])<F(r['one_lower_R'])<F(r['forecast_low_R'])
    print('Lag checks 94/94. Twelve orders and six endpoint calculations passed.')
    print('Stress table, outward intervals and historical comparisons passed.')
if __name__=='__main__':run()
