"""Public verification entry point. Run with an ordinary Python, without -O."""
from pathlib import Path
import sys,json,csv
from fractions import Fraction
from hashlib import sha256
from paths import *
from separate import prices
from verify import assess
from cent import actual

if not __debug__:raise SystemExit('Turn off optimized mode to enable all assertions.')
def load(p):
    return json.loads(Path(p).read_text(encoding='utf-8'))
def h(p):return sha256(Path(p).read_bytes()).hexdigest()
def dec(x):return f'{float(x):.6f}'

def main():
    for row in Path('inputs.sha256').read_text(encoding='ascii').splitlines():
        digest,name=row.split('  ',1)
        assert h(name)==digest,name
    assert len(loans)==9812 and sum(a.v for a in loans)==75959384168901
    assert sum((a.f-a.o) for a in loans)==981402
    assert sum(a.fr and a.f>receivership for a in loans)==2
    assert all(a.o<receivership for a in loans if a.fr)
    assert [a.f for a in loans if a.fr and a.f>receivership]==[settled]*2
    assert all(a.v>0 and a.o<a.f<=a.m for a in loans)
    print('advance rows, principal cents, loan days',len(loans),sum(a.v for a in loans),sum(a.f-a.o for a in loans))
    print('H41 weeks, section 13(3) reports, other credit weeks',W,R,N)
    print('May 31, 2023 H41 and 13(3) face values USD',week[11][1]*10**6,reports[3][1])
    assert day(week[11][0])==day(reports[3][0])==date(2023,5,31)
    assert week[11][1]==93615 and reports[3][1]==107376686000
    print('certificate, endpoint spreads, strict gaps, asymptotic numerator slope')
    for code,ends in [('97.0',(0,Fraction(195,2))),('103.0',(Fraction(513,5),103))]:
        z=load('prices/rounded_'+code+'.json')
        assert z['mode']=='rounded'
        g=prices(z)
        x,y=map(g,ends)
        assert x>0 and y>0
        if code=='103.0':assert g.slope>=0
        m=sum(abs(p)for p in z['pi'][-R:])
        tolerance=min(x,y)*10**6*z['scale']/3650000/m
        assert tolerance>800
        print(code,*(str(x)for x in ends),dec(x),dec(y),g.slope,'USD perturbation',dec(tolerance))
        intgap=min(g(0),g(97))if code=='97.0'else g(103)
        inttol=intgap*10**6*z['scale']/3650000/m
        assert inttol>11000
        print('grid robustness USD',dec(inttol))
    ledgers={};results={}
    for fn in sorted(Path('proofs').glob('*.json')):
        z=load(fn)
        assert z['mode'] in ('full','runrounded')
        assert z['sign'] in (1,-1)
        rate=z.get('surcharge',100)
        bound=assess(z)
        print(fn.stem, 'primal USD',dec(bound['inner']),'dual USD',dec(bound['outer']),'gap USD',dec(bound['gap']))
        if z['mode']=='runrounded':
            ledger,ties=actual(z)
            assert len(ledger)==26 and ties==0
            b=max(abs(x[1]) for x in ledger)
            e=max(abs(x[2]) for x in ledger)
            assert e<50000 and b<50000
            print('  spread bp',rate,'max stock and revenue errors (cents)',b,e)
            if rate!=100 or fn.stem=='runrounded_premium_lo':ledgers[rate]=ledger
        results[fn.stem]=bound
    assert set(ledgers)==set(range(98,103))
    for model in ['full_base','full_coupon','full_premium','runrounded_premium','runrounded_FRtotal']:
        a=results[model+'_lo'];b=results[model+'_hi']
        assert a['sign']==1 and b['sign']==-1
        assert a['outer']<=a['inner']<=b['inner']<=b['outer']
        assert max(a['gap'],b['gap'])<(1 if model.startswith('full')else 11000)
    assert results['full_base_hi']['outer']+4907.01<9043415500-51970000
    assert results['runrounded_premium_lo']['outer']>73798000
    assert results['runrounded_premium_hi']['outer']<75384000
    assert results['runrounded_FRtotal_lo']['outer']>410475000
    assert results['runrounded_FRtotal_hi']['outer']<418865000
    print('Spread grid exactly {98, 99, 100, 101, 102} bp. All checks passed.')
    if '--write' in sys.argv:
        with Path('residuals.csv').open('w',newline='',encoding='ascii')as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(('spread_bp','asof','closing_principal_error_cents','opening_cumulative_receipt_error_cents'))
            for rate in sorted(ledgers):
                for d,a,b,c in ledgers[rate]:w.writerow((rate,day(d),a,b))

if __name__=='__main__':main()
