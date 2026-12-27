"""Regenerate the four empirical tables added in version 3."""
from datetime import date
from fractions import Fraction as F
from pathlib import Path
import csv,sys
from funding_bounds import income_limits
if not __debug__: raise SystemExit('Enable assertions.')
def day(d):
    a=date.fromisoformat(d)
    return ('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()[a.month-1]+' '+str(a.day))
def records(name):
    with Path('funding',name+'.csv').open(encoding='ascii',newline='') as f:
        return list(csv.DictReader(f))
def save(name,rows):
    # These are complete table bodies. The manuscript adds headers and rules.
    raw=''.join(' & '.join(row)+r'\\'+'\n' for row in rows).encode('ascii')
    path=Path('funding',name+'.tex')
    if '--write' in sys.argv:path.write_bytes(raw)
    else:assert raw==path.read_bytes(),name
def dec(v,n=3):
    z=F(v)
    out=format(z,f',.{n}f')
    return '$'+out+'$'if z<0 else out
def main():
    x={r['case']:r for r in records('witnesses')}
    body=[]
    for name in ('envelope','ceiling','active','inactive','vonly'):
        r=x[name]
        title='Valley alone in special column'if name=='vonly'else name.title()
        body.append([title,'$'+r['June_within15']+'$',dec(r['Jun_R'],2),
                     dec(r['gain_May2']),dec(r['gain_Sep14'])])
    save('classes',body)
    base=records('frontier')
    body=[]
    for r in base:
        if r['date'][5:] in {'05-02','06-05','07-03','07-05','08-01','09-01','09-14'}:
            body.append([day(r['date']),dec(r['floor_R']),dec(r['adverse_R']),
                         dec(F(r['issue_R_USD'])/10**6,2),dec(r['guarantee_R']),dec(r['opt_upper_R'])])
    assert len(body)==7
    save('choice',body)
    body=[]
    for r in records('receivers'):
        body.append([r['fund'],day(r['inception']),*(format(int(r[z]),',')for z in
                     ('YTD_June_2024_USD','ITD_June_2024_USD','implied_2023_USD'))])
    save('accounts',body)
    body=[]
    vals=income_limits()
    for rule,k,upper,add,col in [
            ('$V_{50}$',111038,'relaxed',-50,'slack50_floor'),
            ('$V_0$',108147,'recognition',0,'post_floor'),
            ('$V_1$',104932,'gross',F(126500*3*500,3650000),'gross_floor')]:
        Y=vals['y']+vals['lowerF']+add
        assert vals[upper]<Y
        last=max(r['date']for r in base if F(r[col])>0)
        body.append([rule,format(k,','),dec(vals[upper],4),dec(Y,4),dec(base[0][col]),day(last)])
    save('conditions',body)
    print('All four financing tables agree with the dated calculations.')
if __name__=='__main__':main()
