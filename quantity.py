"""Transparent bounds on the two First Republic program loans at 100 bp."""
from accounting import *
def million(t):
    return Q(sum(a.v for a in loans if a.o==t and not a.fr),K)

def charged():
    # Yord + sum_w 7 m_w (p_w+100) - 100(E+R1) - sum_d (p_d+100) F_d.
    # The unsubsidized short bridge block and the two pre-levy spans pay p_d.
    D=3650000
    z=certify(Path('certs/window.json'),'all',1)
    assert z>=749975767
    y=Q(749975767,10**6)
    u=Q(sum(fixed)+sum(window[c][2]*(dt[c]+(c=='V')-window[c][0]) for c in 'SV'),K)
    assert u==1945200
    for d,_,_ in lines:
        assert all(primary[j]==primary[d]for j in range(d-6,d+1))
    c=sum(7*m*(primary[d]+100) for d,_,m in lines)
    w=sum(7*half*(primary[d]+100) for d,_,m in lines)
    assert (c,w)==(22152038650,83825)
    g=(y-dinterest[-1]-half)*D+c-w-100*(u+first()[1])
    # A lower bound on cumulative F during subperiods with a lower rate.
    h={d:(v,m)for d,v,m in week}
    b={d:Q(x-500,10**6)for d,x,_ in reports}
    may=index('2023-05-31');jun=dates[1];jul=index('2023-07-31')
    u0=b[may]-h[may][0]-half
    u1=bf_acct[1]-half
    # H_Wed and H_Tue combined are at least twice the Wednesday close
    # minus the new Wednesday advances. The first five dates are bounded
    # below by Monday, net of permissible additions since each date.
    wed=jul+2
    assert day(jul).weekday()==0 and day(wed).weekday()==2
    new=4*million(jul)+million(jul-3)+million(wed)
    assert million(jul-1)==million(jul-2)==0
    u2=b[jul]-(7*(h[wed][1]+half)-2*(h[wed][0]-half)+new)/5
    assert u0>u1>u2
    correction=sum((550-primary[d])*(u0 if d<=may else (u1 if d<=jun else u2))
                   for d in range(receivership,jul+1))
    assert all(primary[d]==550 for d in range(jul,settled))
    assert correction==50*3*u0+25*(28*u0+30*u1+26*u2)
    return (g+correction)/650/36500,(g,u0,u1,u2,correction)
def cap():
    # The last three closes for H are Thursday through Saturday.
    t=dates[2];assert day(t).weekday()==5 and million(t)==0
    n=t-index('2023-03-13')+1
    assert n==202 and settled-t-1==60
    head=sum((m-half)*7 for d,_,m in week if d<=t-3)
    assert head==18224941-29*7*half
    z=Q(next(v for d,v,_ in reports if d==t)-500,10**6)
    f=bf_acct[2]+half
    h=3*(z-f)-million(t-1)
    return ((bavg[2]+half)*n-head-h+60*f)/36500
def all_bounds():
    y,detail=charged()
    u=cap()
    assert Q(750747,10000)<y<u<Q(751459,10000)
    return y,u
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    x,t=charged()
    print('lower input',*[f'{y:.6f}' for y in t])
    print('F premium',f'{x:.10f}',f'{cap():.10f}')
