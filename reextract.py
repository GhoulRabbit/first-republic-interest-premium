"""Extract the full input table set into an empty folder. No optimization.

Usage: python -B -S reextract.py RAW WINDOW STATEMENTS NEWFOLDER [--rolling]
Run in the repository root. See REPLICATION.md for source directories.
"""
from pathlib import Path
import argparse
from hashlib import sha256
import source,extend,bank_input,statements

def tables(folder):
    return {p.name:p.read_bytes() for p in folder.glob('*.csv')}

def extract(raw,window,financial,dest,rolling=False):
    if not __debug__:raise SystemExit('Enable assertions.')
    if dest.exists() and any(dest.iterdir()):raise ValueError('Use an empty output folder')
    dest.mkdir(exist_ok=True,parents=True)
    fingerprint=sha256((raw/'fed.zip').read_bytes()).hexdigest()
    if fingerprint!=source.HHASH:
        if not rolling:raise ValueError('H41 archive differs. Review the archive or use --rolling to compare its historical observations.')
        # This opt-in applies to the rolling archive alone. Every normalized
        # observation will still have to match byte for byte.
        print('Comparing later H41 archive',fingerprint)
        extend.HHASH=bank_input.HHASH=fingerprint
    source.extract(raw,dest)
    extend.extract(raw,window,dest)
    bank_input.extract_bank(window,raw,dest)
    statements.extract(financial,raw/'btfp.xlsx',dest)
    actual=tables(dest)
    reference=tables(Path('data'))
    if rolling and not reference:raise ValueError('The rolling archive option requires the published data directory.')
    if reference:
        diff=sorted(k for k in set(reference)|set(actual) if reference.get(k)!=actual.get(k))
        if diff:raise ValueError(('Differing tables',diff))
        print('All tables agree byte for byte.')
    assert len(actual)==18
    print('Recreated 18 observation and provenance tables.')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('raw','window','financial','dest'):p.add_argument(k,type=Path)
    p.add_argument('--rolling',action='store_true')
    extract(**vars(p.parse_args()))
