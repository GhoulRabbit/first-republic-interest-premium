"""Build the added series from the Board's public workbooks and H.4.1 archive."""
from source import ET, ZipFile, sha256, write, h41, checked, HHASH, date, timedelta, Path, sys
URL='https://www.federalreserve.gov/regreform/files/dw_data_2023_q{}.xlsx'
DIGESTS=(
 '540e762cfbda568ca2bc79e8061128f6ad8dafd6798d7157b378c0025d5e4b0e',
 '8daec07ca8786b8e5b6e9639afa0db1a2944b800fdd65099fe9ae3ec36ea23f3',
 '1fa9f1bab9471cf4c3e8e0df605ad50bf7fdf7c88c9a61f02cf61c17ff037b50',
 'a827e3fd2cd9e47a8a23bec069494fed901a9d77cce6219cdb0ad17d7d93743d')
LABEL={'SIGNATURE BRIDGE BK NA':'S','SILICON VALLEY BRIDGE BK NA':'V','FIRST REPUBLIC BK':'R'}
def records(z,k):
    x='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
    table=ET.fromstring(z.read('xl/sharedStrings.xml'))
    strings=[''.join(el.itertext()) for el in table.iter(x+'si')]
    sheet=ET.fromstring(z.read(f'xl/worksheets/sheet{k}.xml'))
    for el in sheet.iter(x+'row'):
        r={}
        for cell in el.iter(x+'c'):
            v=cell.findtext(x+'v')
            if not v:continue
            r[cell.get('r')[0]]=strings[int(v)] if cell.get('t')=='s' else v
        yield int(el.get('r')),r
def iso(d):return date(1899,12,30)+timedelta(days=int(d))
def extract(folder,dd,out):
    out.mkdir(exist_ok=True)
    assert sha256((folder/'fed.zip').read_bytes()).hexdigest()==HHASH
    weeks=[row for row in h41(folder/'fed.zip','RESPPALDC') if row[0]<=date(2023,12,6)]
    assert len(weeks)==39
    write(out/'line.csv','wednesday close_millions average_millions',weeks)
    rates=[];loans=[]
    for q,dig in enumerate(DIGESTS,1):
        path=dd/URL.format(q).split('/')[-1]
        assert sha256(path.read_bytes()).hexdigest()==dig
        with ZipFile(path) as z:
            work=list(ET.fromstring(z.read('xl/workbook.xml')).find('{*}sheets'))
            k=next(k for k,el in enumerate(work,1) if el.get('name')=='interest rates')
            for j,c in records(z,k):
                if j>=4 and 'B' in c:rates.append((iso(c['A']),checked(c['B'],100)))
            for j,c in records(z,1):
                if c.get('F') not in LABEL:continue
                d=iso(c['A']);code=LABEL[c['F']]
                if code=='R' and d<date(2023,4,21):continue
                assert c['J'].startswith('Primary Credit')
                loans.append((q,j,code,d,iso(c['B']),iso(c['D']),checked(c['K'],100),
                              checked(c['L'],100),checked(c.get('M','0'),100),checked(c['N'],100)))
    assert [r[0] for r in rates]==[date(2023,1,1)+timedelta(days=j) for j in range(365)]
    assert len(loans)==19
    write(out/'primary.csv','date primary_credit_bp',rates)
    write(out/'discount.csv','quarter row code advance original_maturity paid_in_full initial_bp principal_cents other_outstanding_cents total_outstanding_cents',loans)
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    extract(*map(Path,sys.argv[1:4]))
