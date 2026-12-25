"""Compare each candidate to the same control, alternating on the same core."""
import os
from pathlib import Path
import sys
from time import process_time_ns

sys.path.insert(0,str(Path(__file__).resolve().parent))
from kinds import load, public, read
from bench import interval


if __name__ == '__main__':
    if len(os.sched_getaffinity(0))>1:
        os.execvp('taskset',['taskset','-c',str(max(os.sched_getaffinity(0))),sys.executable,'-P','-s',*sys.argv])
    reps = int(sys.argv[1])
    base = load(sys.argv[2])
    data = [list(read(f)) for f in public()[2:] + sorted(Path('.work/tune').glob('*.in'))]
    for spec in sys.argv[3:]:
        other = load(spec)
        report = []
        differences = []
        for j,cases in enumerate(data):
            pairs = []
            for i in range(reps if j<2 else 2):
                values = [0,0]
                answers = [None,None]
                for k in (0,1) if (i+j)%2 else (1,0):
                    f = (base,other)[k]
                    t = process_time_ns()
                    answers[k] = [f(*c) for c in cases]
                    values[k] = (process_time_ns()-t)/1e6
                assert answers[0] == answers[1]
                pairs.append(values[1]-values[0])
            if j<2:
                report.append(interval(pairs))
            else:
                differences.append(sum(pairs)/len(pairs))
        print(spec,*report, interval(differences),flush=True)
