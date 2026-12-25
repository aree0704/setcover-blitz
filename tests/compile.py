"""Paired compile-only CPU costs, excluding disk I/O."""
import os
from pathlib import Path
import sys
from time import process_time_ns

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bench import interval

if len(os.sched_getaffinity(0))>1:
    os.execvp('taskset',['taskset','-c',str(max(os.sched_getaffinity(0))),
                          sys.executable,'-P','-s',*sys.argv])
base = Path(sys.argv[1]).read_bytes()
for path in sys.argv[2:]:
    data = [base, Path(path).read_bytes()]
    samples = [[],[]]
    for r in range(500):
        for i in ([0,1] if r%2 else [1,0]):
            start = process_time_ns()
            compile(data[i], 'main.py', 'exec')
            samples[i].append((process_time_ns()-start)/1e6)
    print(path, interval(samples[0]), interval(samples[1]),
          interval([y-x for x,y in zip(*samples)]), flush=True)
