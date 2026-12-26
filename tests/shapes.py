"""Pair two functions at a time on each public file, split by shape."""
from pathlib import Path
import os
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from paired import batches,classify,measure

if __name__ == '__main__':
    cpus = os.sched_getaffinity(0)
    if len(cpus)>1:
        os.execvp('taskset',['taskset','-c',str(max(cpus)),sys.executable,'-P','-s',*sys.argv])
    sys.monitoring.use_tool_id(3,'solver entries')
    rounds,base,*specs = sys.argv[1:]
    for batch in batches('public'):
        name,group = next(iter(batch.items()))
        split = {}
        for n,rows,target in group:
            split.setdefault(classify(n,rows),[]).append((n,rows,target))
        print(name,flush=True)
        for spec in specs:
            measure([split],'public',int(rounds),[base,spec],sorted(split),False)
