"""Offline reproduction of v4.0, including the retained earlier results."""
from pathlib import Path
import sys,subprocess
if __name__=='__main__':
    if sys.version_info<(3,12) or not __debug__:
        raise SystemExit('Use Python 3.12 or later, with assertions enabled.')
    assert set(sys.argv[1:])<= {'--write','--new-only'}
    jobs=[('causal',True),('adversary',False),('continuous',True),
          ('sequential_audit',False)]
    if '--new-only' not in sys.argv:jobs.append(('replay_v3',True))
    for name,writes in jobs:
        flags=['--write'] if writes and '--write' in sys.argv else []
        if name=='replay_v3':flags+=['--baseline']
        print('Running',name,*flags,flush=True)
        subprocess.run([sys.executable,'-B','-S','-X','utf8',name+'.py',*flags],
                       cwd=Path(__file__).resolve().parent,check=True)
    print('All requested v4 checks passed.')
