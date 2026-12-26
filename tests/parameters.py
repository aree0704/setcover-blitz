"""Compare constants only where a different choice can make a difference."""
import gc
import os
import sys
from pathlib import Path
from statistics import mean
from time import process_time_ns

sys.path.insert(0,str(Path(__file__).resolve().parent))
from compare import data_for,load,run,interval


def measure(folder,reps,labels,specs):
    funcs = [load(s).__globals__['minimum'] for s in specs]
    data = list(data_for(folder))
    print('rounds',reps,'files',len(data),flush=True)
    gc.disable()
    for name in labels:
        groups = [b[name] for b in data if name in b]
        values = [[] for _ in funcs]
        for j,batch in enumerate(groups):
            trials = [[] for _ in funcs]
            for k in range(reps):
                shift = (j+k//2)%len(funcs)
                seq = list(range(len(funcs)))
                seq = seq[shift:]+seq[:shift]
                for i in seq if (k+j)%2 else reversed(seq):
                    start = process_time_ns()
                    run(funcs[i],batch)
                    trials[i].append((process_time_ns()-start)*1e-6)
                if k%16==15:
                    gc.collect()
            for vs,ts in zip(values,trials):
                vs.extend(ts if len(groups)==1 else [mean(ts)])
            gc.collect()
        for spec,x in zip(specs,values):
            print(name,spec,round(mean(x),4),interval([b-a for a,b in zip(values[0],x)]),flush=True)


if __name__ == '__main__':
    cpus = os.sched_getaffinity(0)
    if len(cpus)>1:
        os.execvp('taskset',['taskset','-c',str(max(cpus)),sys.executable,'-P','-s',*sys.argv])
    measure(sys.argv[1],int(sys.argv[2]),sys.argv[3].split(','),sys.argv[4:])
