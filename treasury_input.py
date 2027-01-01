"""Rebuild the 96 five-year par yields from Treasury's CSV and XML."""
from datetime import datetime
from fractions import Fraction
from pathlib import Path
import csv,hashlib,sys,urllib.request,xml.etree.ElementTree as ET
from funding import plausible,stop,day
root='https://home.treasury.gov/resource-center/data-chart-center/interest-rates/'
sources={
'tsy0.csv':root+'daily-treasury-rates.csv/2023/all?type=daily_treasury_yield_curve&field_tdr_date_value=2023&page&_format=csv',
'tsy2.xml':root+'pages/xml?data=daily_treasury_yield_curve&field_tdr_date_value=2023'}
def run(folder):
    folder.mkdir(exist_ok=True,parents=True)
    for file,url in sources.items():
        p=folder/file
        if not p.exists() and '--fetch' in sys.argv:p.write_bytes(urllib.request.urlopen(url,timeout=60).read())
        print(file,url,hashlib.sha256(p.read_bytes()).hexdigest())
    with (folder/'tsy0.csv').open(encoding='utf-8-sig',newline='')as f:
        a={datetime.strptime(r['Date'],'%m/%d/%Y').date().isoformat():Fraction(r['5 Yr'])*100 for r in csv.DictReader(f)}
    b={r.find('{*}NEW_DATE').text[:10]:Fraction(r.find('{*}BC_5YEAR').text)*100
       for r in ET.parse(folder/'tsy2.xml').findall('.//{*}properties')}
    first='2023-05-01'
    assert a[first]==b[first]==364
    prev=Path('funding/first_par.csv')
    row=f'date,par_5y_bp\n{first},{int(a[first])}\n'.encode()
    if '--initialize' in sys.argv:
        assert not prev.exists() and not Path('funding/par.csv').exists()
        prev.write_bytes(row)
    assert prev.read_bytes()==row
    assert sorted(t for t in a if first<=t<str(day(plausible[0])))==[first]
    dates=[str(day(t)) for t in (*plausible,stop)]
    assert len(dates)==95 and all(a[t]==b[t] and a[t].denominator==1 for t in dates)
    assert sorted(t for t in a if dates[0]<=t<=dates[-1])==dates
    out='date,par_5y_bp\n'+''.join(f'{t},{int(a[t])}\n'for t in dates)
    target=Path('funding/par.csv')
    if '--initialize' in sys.argv:
        assert not target.exists()
        target.write_bytes(out.encode())
    else:assert target.read_bytes()==out.encode()
    print('Treasury CSV and XML agree on all 96 dates.')
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    run(Path(sys.argv[1]))
