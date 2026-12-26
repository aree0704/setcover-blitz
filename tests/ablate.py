"""Compare candidates to the entered baseline on all four public files."""
import os
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from bench import compare
from run_public import public


if __name__ == '__main__':
    cpus = sorted(os.sched_getaffinity(0))
    if len(cpus)>1:
        os.execvp('taskset',['taskset','-c',str(cpus[-1]),sys.executable,'-P','-s',*sys.argv])
    for candidate in sys.argv[3:] or ['main.py']:
        programs = [Path('lab/entered.py'),Path(candidate)]
        for case in public():
            compare(programs,case.stem,int(sys.argv[1]),[case])
        if int(sys.argv[2]):
            compare(programs,'mixed',int(sys.argv[2]),sorted(Path('.work/tune').glob('*.in')))
