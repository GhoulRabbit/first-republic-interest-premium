"""Run all release calculations with the Python 3.12 standard library.

The first pass uses only the normalized inputs and payment certificates.
--write regenerates CSV files, figure coordinates and table fragments.
--baseline adds both version 2 tests and their exhaustive small examples.
"""
import argparse
import subprocess
import sys
from pathlib import Path
def main():
    if not __debug__:raise SystemExit('Enable assertions.')
    if sys.version_info<(3,12):raise SystemExit('Python 3.12 or later is required.')
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    p.add_argument('--baseline',action='store_true')
    args=p.parse_args()
    generated=['funding_verify','disclosure','regret','staged','make_tables','plot_policy']
    checks=['funding_audit','policy_audit','dated_audit','printed_numbers']
    tasks=[('reproduce',['--full']),('crosscheck',[])]if args.baseline else []
    tasks.extend((f,[])for f in generated+checks)
    print('Python',sys.version.split()[0],flush=True)
    for program,opts in tasks:
        if args.write and program in generated+['reproduce']:opts.append('--write')
        print('\n'+program+'.py',*opts,flush=True)
        subprocess.run([sys.executable,'-B','-S','-X','utf8',program+'.py',*opts],
                       cwd=Path(__file__).resolve().parent,check=True)
    print('Every selected test passed.')
if __name__=='__main__':main()
