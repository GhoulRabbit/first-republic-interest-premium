"""Recreate the public funding inputs with Poppler pdftotext.
Python 3.12.  Run from the repository root.  Inputs are ordinary public URLs.
"""
import csv, hashlib, html, io, re, subprocess, sys, urllib.request
from pathlib import Path
from datetime import date

files = {f'{i}-6-30-2024-income-statement.pdf':
         f'https://www.fdic.gov/system/files/2024-08/{i}-6-30-2024-income-statement.pdf'
         for i in (10541,10542,10543)}
ffb = 'Monthly_Activity_Report_2023_October.pdf'
files[ffb] = 'https://ffb.treasury.gov/assets/files/' + ffb
files['jy1829.html'] = 'https://home.treasury.gov/news/press-releases/jy1829'

def table(header, body):
    text = io.StringIO()
    z = csv.writer(text, lineterminator='\n')
    z.writerow(header.split())
    z.writerows(body)
    return text.getvalue().encode()

def page(file,n):
    value = subprocess.check_output(['pdftotext','-f',str(n),'-l',str(n),
                                    '-layout','-enc','UTF-8',str(file),'-'])
    return ' '.join(value.decode().split())
def retrieve(folder):
    folder.mkdir(parents=True, exist_ok=True)
    for file,url in files.items():
        p=folder/file
        if not p.exists():
            b=urllib.request.urlopen(url, timeout=60).read()
            assert b.startswith(b'%PDF') if file.endswith('.pdf') else b'jy1829' in b
            p.write_bytes(b)

def extract(folder):
    account=[];provenance=[]
    for file,url in files.items():
        b=(folder/file).read_bytes()
        provenance.append([file,url,hashlib.sha256(b).hexdigest()])
        if file.startswith('1'):
            x=page(folder/file,1)
            i=int(file[:5])
            assert f'Fund Number: {i}' in x and 'For Period Ending: 06/30/2024' in x
            assert x.index('Year-to-Date')<x.index('Inception-to-Date')
            a,b=re.search(r'Penalties Interest and Termination Fees ([\d,]+) ([\d,]+)',x).groups()
            inc=re.search(r'Inception Date: (\d\d)/(\d\d)/2023',x).groups()
            y,l=(int(z.replace(',','')) for z in (a,b))
            account.append([i,date(2023,*map(int,inc)),y,l,l-y])
    x=page(folder/ffb,4)
    assert 'FDIC in its capacity as receiver for FRB' in x
    assert 'FDIC 2023-G1 Trust 09/15 $50,000,000,000.00 05/04/28 4.445% S/A' in x
    text=html.unescape(re.sub('<[^>]*>',' ',(folder/'jy1829.html').read_text(encoding='utf8')))
    text=' '.join(text.split())
    assert '$49.4 billion disbursement in connection with a September 15, 2023' in text
    assert 'receiver for First Republic Bank' in text
    return {
        'receivers.csv': table('fund inception YTD_June_2024_USD ITD_June_2024_USD implied_2023_USD',account),
        'note.csv': table('issue maturity principal_USD annual_coupon_millibp connected_disbursement_USD',
                          [['2023-09-15','2028-05-04',50000000000,444500,49400000000]]),
        'sources.csv':table('filename url sha256',provenance)}
def main():
    if not __debug__: raise SystemExit('Enable assertions.')
    folder=Path(sys.argv[1]);target=Path('funding')
    if '--fetch' in sys.argv: retrieve(folder)
    tables=extract(folder)
    target.mkdir(exist_ok=True)
    for name,x in tables.items():
        p=target/name
        if '--initialize' in sys.argv:
            if p.exists():raise ValueError('Use an empty directory for initialization.')
            p.write_bytes(x)
        elif name=='sources.csv' and '--rolling-html' in sys.argv:
            assert p.read_bytes().splitlines()[:-1]==x.splitlines()[:-1]
            assert p.read_bytes().splitlines()[-1].rsplit(b',',1)[0]==x.splitlines()[-1].rsplit(b',',1)[0]
            print('Treasury page checked by content. New fingerprint',x.splitlines()[-1].rsplit(b',',1)[-1].decode())
        else: assert p.read_bytes()==x,name
    print('Three operating statements, the FFB activity report and the Treasury statement checked.')
if __name__=='__main__':main()
