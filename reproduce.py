"""Run the new results from the 2023 ledgers. Python 3.12, standard library."""
import csv,sys,json
from pathlib import Path
from fractions import Fraction as Q
from hashlib import sha256
if not __debug__:raise SystemExit('Enable assertions for verification.')
from expanded import recheck,groups
from twins import compare
from benchmark import ordinary,universe,K,U
from slots import exhaustive
from orders import test as ordered_test
from march import march
from clocktest import needed,lag_bounds
from accounting import check_inputs,diagnostic,first,nominal,footnote
from quantity import charged,cap
from support import results
labels=['may1_99','may1_100','may1_101','may2_104','smaller','larger','valley_low','valley_high']
def amounts(row):
    return [row['fee'][k]/1000000 for k in ('S','V','R','F','FR','total')]
def fmt(xs):
    return [f'{x:.8f}' for x in xs]
def make():
    print('Withdrawn at face on the last date unless the published schedule splits a payment.')
    print('DW rows / ordinary rows / regional BTFP groups',len(universe),len(ordinary),len(list(groups())))
    q=check_inputs()
    c,e,z,m=march()
    print('March center, half-width and 2022 edge',c,e,z)
    for k,p in m.items():print('March',k,*fmt(p))
    r,s=lag_bounds()
    print('May 1 R balance (million)',*fmt(first()))
    for i in (1,2):
        a,b=needed(i)
        assert a>q[i][6]+Q(1,2) and b-r>q[i][6]-Q(1,2) and a-s<q[i][6]+Q(1,2)
        print('YTD',i+1,'if May 1',*fmt([a,b]),'if May 2',*fmt([a-s,b-r]))
    print('cut, excess in certificate units, extra dollars of receipt tolerance, priced exits')
    for name,y,t,n in results():print(name,f'{y:.9f}',f'{t:.4f}',n)
    fl,details=charged();fu=cap()
    tl,tu=nominal()
    print('Value inputs',*fmt(details))
    print('F, million',*fmt([fl,fu]))
    print('Combined premium, million',*fmt([tl,tu]))
    got,inc,y=diagnostic()
    for i,row in enumerate(got):print('YTD BTFP/PPPLF/sum/error',i+1,*fmt(row))
    print('Q3 other independent difference',*fmt(inc))
    print('PPPLF annual',*fmt(y))
    print('Footnote ceiling and minimum inflow, million',*footnote())
    output=[];ledgers=Path('ledgers')
    def display(name,w,row):
        a=amounts(row)
        if w['rate']==100:
            assert tl<=a[-1]<=tu and fl<=a[3]<=fu
        elif w['rate']==104:assert w['delay']==1
        else:assert w['rate'] in (99,101) and w['delay']==0
        line=[name,w['rate'],w['delay'],*fmt(a),row['stock'],row['receipt'],row['ties']]
        print(*line);output.append(line)
        for i,fee in enumerate(row['cutoff'][:3]):
            # The combined other-loan figure, not the independently rounded components.
            assert abs(fee+got[i][1]-q[i][14])+got[i][-1]<Q(1,2)
    print('case, rate, lag, S V R F FR sum (million), max stock and interest errors (cents), ties')
    combos=set()
    for tag in labels:
        w=json.loads((ledgers/(tag+'.json')).read_bytes())
        combos.add((w['rate'],w['delay']))
        out=recheck(w,ledgers)
        display(tag,w,out)
        if tag=='may1_100':
            twin=compare(w,ledgers)
            for k in out:
                if k!='fee':assert out[k]==twin[0][k]
            for name,ans in zip(('valley_later','valley_earlier'),twin):
                display(name,w,ans)
                print('Valley share, percent',*fmt([100*ans['fee']['V']/ans['fee']['total']]))
            print('DW cumulative',*fmt(out['Y'])); print('DW differences',*fmt(out['Q']))
            print('BTFP cumulative, daily rounding',*fmt(out['cutoff']))
    assert combos=={(99,0),(100,0),(101,0),(104,1)}
    print('Ordered slots: interval patterns, obstructed patterns, margins, priority tests')
    e=exhaustive(3,3,range(6));assert e==(56,1,14336,37856);print('3 x 3',*e)
    if '--full' in sys.argv:
        e=exhaustive(4,4,range(5));assert e==(715,78,331474,1116505);print('4 x 4',*e)
    print('Ordered supports: patterns, obstructed patterns, squares, rankings, matching tests')
    for size,answer in ((3,(84,5,840,1116,1512)),(4,(3060,1101,162180,313416,528768))):
        if size==4 and '--full' not in sys.argv:continue
        e=ordered_test(size);assert e==answer
        print(size,'x',size,*e)
    if '--write' in sys.argv:
        with Path('cases.csv').open('w',encoding='ascii',newline='') as f:
            out=csv.writer(f,lineterminator='\n')
            out.writerow('case bp delay S_m V_m R_m F_m FR_m sum_m error_stock_cent error_interest_cent ties'.split())
            out.writerows(output)
    print('All retained conditions passed.')
if __name__=='__main__':make()
