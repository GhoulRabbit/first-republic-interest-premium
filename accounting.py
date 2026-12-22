"""Independent arithmetic checks. Dollars in millions unless indicated."""
from benchmark import *
from fractions import Fraction as Q
half=Q(1,2)
def on(q):
    return [list(map(int,v)) for v in rows(q)]
def check_inputs():
    led=[tuple(map(int,w[2:])) for w in rows('annual')]
    assert led[:-1]==list(zip(bopen,bend,bearn,tfpstock,tfpincome))
    assert led[-1]==(5276,3473,6284,129178,4128)
    q=on('quarterly')
    assert [r[0] for r in q]==[1,2,3]
    assert tuple(r[1] for r in q)==dstock[:3] and tuple(r[6] for r in q)==dinterest[:3]
    assert tuple(r[9] for r in q)==davg and tuple(r[10] for r in q)==bavg
    assert tuple(r[5] for r in q)==bf_acct and tuple(r[4] for r in q)==(180100,109128,70608)
    assert sum(1 for _ in rows('statement_sources'))==19
    for j,r in enumerate(q):
        assert r[6]-(q[j-1][6] if j else 0)==r[12]
        assert r[14]-(q[j-1][14] if j else 0)==r[13]
        assert r[14]==r[7]+r[8]
    return q
def diagnostic():
    q=check_inputs()
    # Interest at 35 basis points for PPPLF, on the previous close.
    got=[]; years={d:(Q(a,10**6),Q(y,10**6))for d,a,y in reports}
    tiny=Q(1,2000)
    for r,d in zip(q,dates):
        balance,z=years[d]
        assert abs(balance-r[2])+tiny<half
        days=d-begin
        jp=Q(days*r[11]+11450-r[3])*35/3650000
        je=(days+2)*half*35/3650000
        other=z+jp
        assert abs(jp-r[8])+je<half and abs(other-r[14])+je+tiny<half
        assert (abs(z-r[7])+tiny<half)==(r[0]!=2)
        got.append((z,jp,other,je+tiny))
    assert got[1][0]-tiny>1211+half
    high=got[2][2]+got[2][3]-got[1][2]+got[1][3]
    low=got[2][2]-got[2][3]-got[1][2]-got[1][3]
    assert high<1440-half and low>1439-half
    # Whole weeks through Dec. 27. Remove Dec. 29-30, 2022 and add Dec. 28-30, 2023.
    # With no new PPPLF loans, bounding the edges by adjacent Wednesday levels suffices.
    ds=range(start+6,finish,7);n=len(ds)
    assert n==52 and day(ds[-1])==date(2023,12,27)
    total=sum(7*wks[d,'J'][1]for d in ds)
    assert total==2695693
    a=[x for x,_ in (wks[d,'J']for d in range(start-1,stop,7))]
    assert a==sorted(a,reverse=True)
    jlo=(total-7*n*half-2*(a[0]+half)+3*(a[-1]-half))*35/3650000
    jhi=(total+7*n*half-2*(a[1]-half)+3*(a[-2]+half))*35/3650000
    z=years[finish][1]
    assert 26-half<jlo<=jhi<26+half
    assert 4154-half<z-tiny+jlo<=z+tiny+jhi<4154+half
    return got,(low,high),(jlo,jhi)
def footnote():
    l=index('2023-09-27');r=index('2023-10-11')
    assert stamps[l][0]==81883 and stamps[r][0]==58257
    assert l<dates[2]<end['S']<r
    bound=stamps[l][0]-stamps[r][0]+1
    inflow=53500-bound
    assert bound==23627 and inflow==29873
    return bound,inflow
def first():
    # Apr 27-30: four balances before the First Republic transfer.
    # May 1-3: three balances after it; each at least the May 3 close.
    close,av=stamps[index('2023-05-03')]
    assert (close,av)==(228217,192066)
    max_two=(7*(av+half)-3*(close-half))/4
    fface=Q(sum(a.mass for a in pools if a.kind=='F'),K)
    low=close-half-max_two-fface
    high=Q(window['R'][2],K)
    assert low>49000 and max_two<stamps[48][0]-half
    return low,high
def nominal():
    # The March 29 closing observation controls a possible loss on each
    # of 11 dates. Thereafter 35 whole weeks have mean half-width 0.5.
    ref,_=total_info()
    assert ref==33612910 and len(lines[3:])==35
    w=7*35*half
    v=Q(window['V'][2],K)
    l,h=first()
    return (ref-w-11*half-v-h)/36500,(ref+w-v-l)/36500
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    got,increment,year=diagnostic()
    for z in got:print('BTFP, PPPLF, sum, tolerance',*[f'{x:.7f}'for x in z])
    for k,pair in [('Q3 increment',increment),('Annual PPPLF',year),('R May 1',first()),('100 bp total',nominal())]:
        print(k,*[f'{x:.8f}' for x in pair])
    print('Maximum decline / minimum inflow',*footnote())
