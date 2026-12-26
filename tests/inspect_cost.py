"""Per-shape setup and total CPU on public examples, with file order preserved."""
import gc
import os
import sys
from pathlib import Path
from time import process_time_ns
from statistics import mean

sys.path.insert(0,str(Path(__file__).resolve().parent))
from compare import classify, groups, public, load, interval, run
import setup


if __name__ == '__main__':
    cpus = os.sched_getaffinity(0)
    if len(cpus)>1:
        os.execvp('taskset',['taskset','-c',str(max(cpus)),sys.executable,'-P','-s',*sys.argv])
    gc.disable()
    setup.found = 0
    m = sys.monitoring
    m.use_tool_id(3,'setup')
    m.register_callback(3,m.events.PY_START,setup.record)
    funcs = [load(p).__globals__['minimum'] for p in sys.argv[2:]]
    for path in public()[2:]:
        data = {}
        for cases in groups(path).values():
            for case in cases:
                data.setdefault(classify(*case[:2]),[]).append(case)
        for profile in [False,True]:
            print(path.stem, 'setup' if profile else 'total', flush=True)
            for label,cases in sorted(data.items()):
                values = [[] for f in funcs]
                for k in range(int(sys.argv[1])):
                    if profile:
                        m.set_events(3,m.events.PY_START)
                    for i in (range(len(funcs)) if k%2 else reversed(range(len(funcs)))):
                        if profile:
                            cpu = setup.cost(funcs[i],cases)
                        else:
                            start = process_time_ns()
                            run(funcs[i],cases)
                            cpu = (process_time_ns()-start)/1e6
                        values[i].append(cpu)
                    m.set_events(3,0)
                    if k%16==15:
                        gc.collect()
                print(label,len(cases),*(round(mean(x),3) for x in values),
                      interval([b-a for a,b in zip(values[0],values[-1])]),flush=True)
