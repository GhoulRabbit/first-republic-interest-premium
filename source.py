"""Extract the three Board releases without using any proprietary series."""
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from decimal import Decimal
from datetime import date,timedelta,datetime
from hashlib import sha256
from collections import Counter
import csv,re,subprocess,sys

XLSX = 'https://www.federalreserve.gov/publications/files/section-11s-btfp-transaction-specific-disclosures-03-12-25.xlsx'
H41 = 'https://www.federalreserve.gov/datadownload/Output.aspx?rel=H41&filetype=zip'
XHASH = '15588b715493654fcfce099979b90debbb70303752c9d5499da4028f1554ea82'
HHASH = '0d58de73c7b49f09fd579f9dc37ba98a450ef740f9e9cd8c195e349ce3608510'
DS = date(2023,3,9)
D1 = date(2025,3,12)

def write(p,header,records):
    with Path(p).open('w',encoding='utf-8',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(header.split())
        out.writerows(records)

def checked(n,unit):
    x=Decimal(n)*unit
    assert abs(x-round(x))<Decimal('0.01'), x
    return round(x)

def section11(path):
    assert sha256(path.read_bytes()).hexdigest()==XHASH
    fields='ABCDIKLM'
    with ZipFile(path) as z:
        x='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
        tab=ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
    groups={}
    for row in tab.iter(x+'row'):
        if row.get('r')=='1':continue
        fields0={c.get('r')[0]:c.findtext(x+'v') for c in row if c.get('r')[0] in fields}
        a,b,c,d,i,k,l,m=[fields0[s]for s in fields]
        o,T,F=[date(1899,12,30)+timedelta(days=int(v))for v in (a,b,d)]
        assert int(c)==(T-o).days and o<F<=T
        V=checked(k,100)
        R=checked(l,10_000)
        C=checked(m,100)
        yield int(row.get('r')),o,T,F,groups.setdefault(i,len(groups)+1),int(i=='4114567'),V,R,C

def h41(path,stem='H0.RESPPALDK'):
    wanted=[stem+'_N.WW',stem+'_XAW_N.WW']
    series={q:{} for q in wanted}
    with ZipFile(path)as z,z.open('H41_data.xml')as f:
        q=''
        for line in f:
            if b'SERIES_NAME=' in line:
                q=re.search(rb'SERIES_NAME="([^"]+)"',line).group(1).decode()
            if q in wanted and b'OBS_STATUS="A"' in line:
                d=date.fromisoformat(re.search(rb'TIME_PERIOD="([^"]+)"',line).group(1).decode())
                if DS<=d<=D1:
                    assert d not in series[q]
                    series[q][d]=int(re.search(rb'OBS_VALUE="(\d+)"',line).group(1))
    assert all(len(series[q])==105 for q in wanted)
    for i in range(105):
        d=DS+timedelta(days=6+7*i)
        yield d,*(series[q][d]for q in wanted)

def reports(folder):
    months='January February March April May June July August September October November December'.split()
    for p in sorted(folder.glob('13-3-report-btfp-*.pdf')):
        out=subprocess.run(['pdftotext','-layout',str(p),'-'],capture_output=True,check=True)
        doc=' '.join(out.stdout.decode('utf-8').split())
        assert 'nearest thousand' in doc
        m=re.findall(r'As of (\w+) (\d+), (202[345])',doc)[-1]
        d=date(int(m[2]),months.index(m[0])+1,int(m[1]))
        # The first report places Treasury protection BEFORE its table.
        vv=[int(s.replace(',',''))for s in re.findall(r'\$\s?([\d,]+)',doc) if s!='25']
        B,C,Y=vv[-3:]
        assert B%1000==C%1000==Y%1000==0
        yield d,B,C,Y,'https://www.federalreserve.gov/publications/files/'+p.name,sha256(p.read_bytes()).hexdigest()

def extract(folder,out):
    out.mkdir(exist_ok=True)
    write(out/'loans.csv','row advance maturity final borrower first_republic principal_cents basis_points pledge_cents',section11(folder/'btfp.xlsx'))
    write(out/'h41.csv','wednesday close_millions average_millions',h41(folder/'fed.zip'))
    oce=[row for row in h41(folder/'fed.zip','RESPPALDC') if date(2023,5,3)<=row[0]<=date(2023,11,29)]
    write(out/'other.csv','wednesday close_millions average_millions',oce)
    write(out/'reports.csv','asof balance_usd pledge_usd accrual_usd url sha256',reports(folder/'periodic'))
if __name__=='__main__':
    extract(Path(sys.argv[1] if len(sys.argv)>1 else '.'),Path(sys.argv[2] if len(sys.argv)>2 else 'data'))