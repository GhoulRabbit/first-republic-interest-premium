"""Bounds for all real quotations, with the dates fixed.
For each fourth of a bp, bound the error of linear interpolation
of the one-date optimal reserve and carry the allowance backward.
"""
from fractions import Fraction as F
from causal import D,ds,eta,s,plausible,day,save,face,K,gain,lower,upper,start
def report():
    out=[];val=F(49400,D)
    for tick in [1,2,4]:
        g=s.game(ds,interval=tick,check=True)
        err=0
        for w in g:
            H=s.hull([(b+w.floor,a)for _,b,a in w.later]+[(0,F(0))])
            b=H[0][1]
            assert b<w.A
            err+=F(w.costs.step**2,4*(w.A-b))
        fac=val/(247*tick)
        opt=g[0].reserve[0][2]
        out.append([tick,fac*opt,fac*err,fac*(opt+err)])
    save('continuous','steps_per_bp lower error upper',out)
    assert 3890835 < out[-1][1]*10000 and out[-1][-1]*10000 < 3890893
    print('Real bids, multiple:',*[format(x,'.9f') for x in out[-1][1:]])
    # Exact single-issue value against continuous rates, by date.
    cuts=[]
    for i,w in enumerate(g):
        V=F(w.A,247*tick)
        f=B=F(0)
        if i+1<len(g):
            n=g[i+1]
            f=F(n.A-n.costs.start,247*tick)
            B=F(n.A+w.floor,247*tick)
        cuts.append(max(V/4,V*f/(B+f)if f>0 else 0))
    n=g[1];w=g[0]
    f=F(n.A-n.costs.start,247*tick)
    B=F(n.A+w.floor,247*tick)
    V=F(w.A,247*tick)
    c=V*B/(B+f)
    assert F(w.costs.start,247*tick)<=c<=B
    assert V-c==c*f/B==max(cuts)
    print('Real bids, single:',format(val*max(cuts),'.9f'),
          'opening adverse quote',format(c*eta/sum(ds),'.9f'))
    assert 46423770<val*max(cuts)*100000<46423771
    assert 75148<(val*max(cuts)-out[-1][-1])*1000
    assert (val*max(cuts)-out[-1][1])*1000<75155
    # Every admissible first action when one issue is permitted and the first
    # quote is seen. Re-use the integer grid, conditional on the full minimax cap.
    g=s.game(ds)
    P=s.single(g)[0][0]/247
    for p in [364,389,414]:
        c=F(p*sum(ds))/eta
        assert c<B and V-c>P
        bot=max((V-c-P)/(V-c),(f-P)/(B-c),F(0))
        top=min(F(1),P/c)
        assert 0<=bot<=f/B<=top<=1
        assert max(c*bot,V-c-(V-c)*bot,f-(B-c)*bot)==P
        assert max(c*top,V-c-(V-c)*top,f-(B-c)*top)==P
        print('Rate',p,'feasible single face range (billions)',
            format(bot*50,'.6f'),format(top*50,'.6f'),
            'lower-envelope outcomes at endpoints:',
            *[format(gain(lower,{start:(x*face,p)}),'.6f')for x in (bot,top)])
if __name__=='__main__':report()
