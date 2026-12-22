"""Extract the surrounding discount-window portfolio and national series."""
from extend import *
from collections import defaultdict
import re
first=date(2022,12,29)
last=date(2024,1,3)
quarter=[('2022_q4','bf31665273ec79acb45c0170dd57d07f3ec2a32474ce8f92e3d5eb392a0f4d85')]
quarter += [('2023_q'+str(j+1),h) for j,h in enumerate(DIGESTS)]
quarter.append(('2024_q1','80e5591e1a89abea8bea2c1b9739e2c06622dded7c97cf02ceb36d8e8ded7f03'))
def official(path):
    assert sha256(path.read_bytes()).hexdigest()==HHASH
    wants={f'RESPPALD{c}{tag}_N.WW':(c,i) for c in 'PQSJ' for i,tag in enumerate(('','_XAW'))}
    values=defaultdict(dict)
    with ZipFile(path) as z,z.open('H41_data.xml') as h:
        key=''
        for row in h:
            if b'SERIES_NAME=' in row:key=re.search(rb'SERIES_NAME="(.*?)"',row)[1].decode()
            if key in wants and b'OBS_STATUS="A"' in row:
                d=date.fromisoformat(re.search(rb'TIME_PERIOD="(.*?)"',row)[1].decode())
                if first-timedelta(1)<=d<=last:
                    assert wants[key] not in values[d]
                    values[d][wants[key]]=int(re.search(rb'OBS_VALUE="(\d+)"',row)[1])
    assert len(values)==54
    for d,r in sorted(values.items()):
        for c in 'PQSJ':yield d,c,r[c,0],r[c,1]
def extract_bank(dd,folder,out):
    out.mkdir(exist_ok=True)
    labels={'Primary Credit':'P','Secondary Credit':'Q','Seasonal Credit':'S'}
    rates={};adv=[];units={};entry=[];due=[]
    for period,dig in quarter:
        name='dw_data_'+period+'.xlsx';path=dd/name
        assert sha256(path.read_bytes()).hexdigest()==dig
        entry.append(('https://www.federalreserve.gov/regreform/files/'+name,dig))
        with ZipFile(path) as z:
            work=list(ET.fromstring(z.read('xl/workbook.xml')).find('{*}sheets'))
            k=next(k for k,el in enumerate(work,1) if el.get('name')=='interest rates')
            for i,r in records(z,k):
                if i>=4 and 'B' in r:
                    d=iso(r['A'])
                    assert d not in rates
                    rates[d]=tuple(checked(r[h],100) for h in 'BCD')
            for j,r in records(z,1):
                if j<5 or 'D' not in r or 'J' not in r:continue
                t=iso(r['A']);f=iso(r['D'])
                if t>last or f<=first:continue
                v,y,w=[checked(r.get(k,'0'),100) for k in 'LMN']
                assert v+y==w and v>0 and t<f
                cat=labels[r['J'].rstrip('*')]
                district=int(re.search(r'\((\d+)\)',r['E'])[1])
                unit=units.setdefault(str(r['I']).zfill(9),len(units)+1)
                assert checked(r['K'],100)==rates[t]['PQS'.index(cat)]
                adv.append((period,j,unit,district,t,f,cat,v,w))
                due.append((period,j,iso(r['B'])))
    assert len(adv)==13345,len(adv)
    write(out/'maturity.csv','workbook row original_maturity',due)
    write(out/'surround.csv','workbook row unit district draw final credit cents outstanding_cents',adv)
    write(out/'window_rates.csv','day primary secondary seasonal',
          ((d,*v) for d,v in sorted(rates.items()) if first<=d<=last))
    write(out/'window_week.csv','wednesday credit close_millions mean_millions',official(folder/'fed.zip'))
    write(out/'window_sources.csv','url sha256',entry)
if __name__=='__main__':
    extract_bank(*map(Path,sys.argv[1:4]))
