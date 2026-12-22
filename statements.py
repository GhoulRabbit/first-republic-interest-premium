"""Extract controls and selected diagnostics from Board financial statements.

Usage: python statements.py DIRECTORY_WITH_PDFS BTFP_WORKBOOK OUTPUT
No OCR. The table labels, current and comparative columns and component sums
are tested separately. Source names are the original PDF basenames.
"""
from source import XHASH,sha256,write
from extend import records
from zipfile import ZipFile
from pathlib import Path
import re,subprocess,sys
names=['Boston','New York','Philadelphia','Cleveland','Richmond','Atlanta',
       'Chicago','St. Louis','Minneapolis','Kansas City','Dallas','San Francisco','Combined']
q2023=('20230609','20230818','20231117')
q2024=('20240517','20240823','20241122')
def read(p):
    text=subprocess.check_output(['pdftotext','-enc','UTF-8','-layout',str(p),'-']).decode('utf8')
    return [' '.join(line.split()) for line in text.splitlines() if line.strip()]
def cells(text,label):
    pat=re.compile(r'^'+re.escape(label)+r'[0123]? (.+)$',re.I)
    for line in text:
        m=pat.match(line)
        if m:
            tail=m[1].replace(',','').replace('—','0').replace('–','0')
            parts=tail.replace('$','').split()
            if all(x.isnumeric() for x in parts):yield list(map(int,parts))
def annual(text):
    bank=list(cells(text,'Loans to depository institutions'));bt=list(cells(text,'BTFP'))
    assert len(bank[0])==len(bank[1])==2 and len(bt[0])>=3 and len(bt[-1])==2,(bank,bt)
    assert sum(bt[0][:-1])==bt[0][-1]
    return bank[0][1],bank[0][0],bank[1][0],bt[0][-1],bt[-1][0]
def aux(text,k):
    cut=next(i for i,s in enumerate(text) if s=='Average daily loan balance:')
    def values(a,b):
        return tuple(next(cells(text[a:b],name))[k] for name in ('Primary, secondary, seasonal, and other credit','BTFP','PPPLF'))
    return values(cut-10,cut)+values(cut,cut+8)
def quarterly(text,k):
    d=list(cells(text,'Loans to depository institutions'))
    other=list(cells(text,'Other loans'))
    b=list(cells(text,'BTFP'));j=next(cells(text,'PPPLF'))
    duo=next(cells(text,'credit'))
    yd,yb,yj,ad,ab,aj=aux(text,0)
    assert d[0][1]==5276 and d[1][-2]==yd and other[1][-2]==yb+yj
    assert len(duo)==len(b[1])==6 and duo[-1]==d[0][0] and b[1][-1]==b[0][0]
    assert sum(duo[:5])==duo[-1] and sum(b[1][:5])==b[1][-1]
    if k==2:
        assert any('with a balance of $54 billion as of September 30, 2023 was fully repaid on October 10, 2023' in x for x in text)
    return [d[0][0],b[0][0],j[0],duo[0],b[1][0],yd,yb,yj,ad,ab,aj,d[1][0],other[1][0],other[1][-2]]
def maturities(page,combined):
    tab=next(cells(page,'BTFP'))
    window=[n for row in page for text in ('Primary, secondary, seasonal, and other credit',
            'Primary, secondary, and seasonal credit') for n in cells([row],text)if len(n)>=4]
    assert len(window)==2
    def strip(x,m):
        if combined:
            assert x[0]==0
            x=x[1:]
        assert len(x)>=m+1 and not any(x[m:-1]) and sum(x[:m])==x[-1],x
        return x[:m]
    return [*strip(window[1],2),*strip(window[0],2),*strip(tab,3)]
def extract(folder,xls,out):
    out.mkdir(exist_ok=True)
    refs=[]
    def get(name):
        src=folder/(name+'.pdf')
        refs.append(('https://www.federalreserve.gov/aboutthefed/files/'+src.name,sha256(src.read_bytes()).hexdigest()))
        return read(src)
    districts=[];by_year=[];by_quarter=[]
    for i,s in enumerate(names,1):
        paper=get(s.lower().replace(' ','').replace('.','')+'finstmt2023')
        districts.append((i,s,*annual(paper)))
        by_year.append([i,*maturities(paper,i>=12)])
        if s=='Combined':
            assert list(cells(paper,'PPPLF'))[-1][0]==26
            assert list(cells(paper,'Other loans'))[1][0]==4154
    write(out/'annual.csv','number name DW_open DW_close DW_interest BTFP_close BTFP_interest',districts)
    q=[]
    for i,(s,t) in enumerate(zip(q2023,q2024)):
        a=get('quarterly-report-'+s);b=get('quarterly-report-'+t)
        r=quarterly(a,i)
        dwrow=next(cells(a,'credit'))
        prog=list(cells(a,'BTFP'))[1]
        assert len(dwrow)==len(prog)==6 and not any(dwrow[3:5])
        by_quarter.append([i+1,*dwrow[1:3],*prog[1:5]])
        assert tuple(r[5:11])==aux(b,1)
        q.append((i+1,*r))
    write(out/'quarterly.csv','quarter DW_close BTFP_close PPP_close DW_bucket BTFP_bucket DW_ytd BTFP_ytd PPP_ytd DW_avg BTFP_avg PPP_avg DW_increment Other_increment Other_ytd',q)
    write(out/'annual_maturity.csv','district open15 open90 close15 close90 b15 b90 b365',by_year)
    write(out/'quarter_maturity.csv','quarter d15 d90 b15 b90 b365 bmore',by_quarter)
    write(out/'statement_sources.csv','url sha256',refs)
    assert sha256(xls.read_bytes()).hexdigest()==XHASH
    with ZipFile(xls) as z:
        rows=[(names.index(c['E'])+1,) for i,c in records(z,1) if i>1]
    assert len(rows)==9812 and max(rows)==(12,)
    write(out/'district.csv','district',rows)
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    extract(*map(Path,sys.argv[1:]))
