"""Measure CPU up to first search or first lazy build in separate profile runs."""
from pathlib import Path
import os
from statistics import mean
import sys
from time import process_time_ns

sys.path.insert(0,str(Path(__file__).resolve().parent))
from architecture import groups,load,public,interval


def record(code,offset):
    global found
    if not found and code.co_name in ('search','pair','build','plain','packed','tight','ceiling'):
        found = process_time_ns()


def cost(solver,group):
    global found
    total = 0
    for n,rows,answer in group:
        found = 0
        start = process_time_ns()
        got = solver(n,rows)
        if got!=answer or not found:
            raise ValueError((got,answer,found))
        total += found-start
    return total/1e6


if __name__=='__main__':
    if len(os.sched_getaffinity(0)) > 1:
        os.execvp('taskset',['taskset','-c',str(max(os.sched_getaffinity(0))),
                            sys.executable,'-P','-s',*sys.argv])
    monitor = sys.monitoring
    monitor.use_tool_id(3,'start')
    monitor.register_callback(3,monitor.events.PY_START,record)
    found = 0
    for name in sys.argv[2:]:
        methods = [load(p).__globals__['minimum'] for p in ['lab/third.py',name]]
        for case in public()[2:] + ['training']:
            files = sorted(Path('.work/training').glob('*.in')) if case=='training' else [case]
            records = [[],[]]
            for j,path in enumerate(files):
                group = [x for batch in groups(path).values() for x in batch]
                samples = [[],[]]
                for k in range(int(sys.argv[1]) if len(files)==1 else 8):
                    monitor.set_events(3,monitor.events.PY_START)
                    for i in ([1,0] if (k+j)%2 else [0,1]):
                        samples[i].append(cost(methods[i],group))
                    monitor.set_events(3,0)
                for i in range(2):
                    records[i].extend(samples[i] if len(files)==1 else [mean(samples[i])])
            print(name,case if case=='training' else case.stem,*map(interval,records),
                  interval([b-a for a,b in zip(*records)]),flush=True)
