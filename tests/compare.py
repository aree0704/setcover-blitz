"""Rotate any number of in-memory solvers. Use original point order."""
import gc
import os
from pathlib import Path
from statistics import mean
import sys
from time import process_time_ns

sys.path.insert(0, str(Path(__file__).resolve().parent))
from architecture import groups, load, public, run, interval


def classify(n, rows):
    if n < 25:
        return 'small'
    sizes = list(map(len, rows))
    width = max(sizes)
    spread = width - min(sizes)
    if spread == 0:
        return 'equal7+' if width >= 7 else 'equal3-6'
    if spread < 3:
        return 'close'
    total = sum(sizes)
    if total >= 9*n:
        return 'dense5+' if spread >= 5 else 'dense3-4'
    return 'sparse' if total < 6*n else 'medium'


def data_for(name):
    paths = public()[2:] if name == 'public' else sorted(Path('.work', name).glob('*.in'))
    assert paths
    for path in paths:
        batch = {}
        for cases in groups(path).values():
            for n, rows, target in cases:
                label = path.stem if name == 'public' else classify(n, rows)
                batch.setdefault(label, []).append((n, rows, target))
        yield batch


def start(code, offset):
    global nodes
    if code.co_name in ('search','pair','plain','tight','visit','finish'):
        nodes += 1
    else:
        return sys.monitoring.DISABLE


def compare(name, rounds, specs):
    global nodes
    funcs = [load(s).__globals__['minimum'] for s in specs]
    data = list(data_for(name))
    print(name, len(data), rounds, *specs, flush=True)
    for kind in sorted(set().union(*data)):
        cases = [b[kind] for b in data if kind in b]
        calls = []
        for f in funcs:
            nodes = 0
            sys.monitoring.set_events(3, sys.monitoring.events.PY_START)
            for group in cases:
                run(f, group)
            sys.monitoring.set_events(3, 0)
            calls.append(nodes)
        print(kind, sum(map(len,cases)), 'calls', *calls, flush=True)
    totals = [[] for f in funcs]
    by = {}
    gc.disable()
    for file_no, batch in enumerate(data):
        sums = [0.0]*len(funcs)
        for label, group in batch.items():
            elapsed = [[] for f in funcs]
            for r in range(rounds):
                order = list(range(len(funcs)))
                split = (file_no+r//2) % len(funcs)
                order = order[split:] + order[:split]
                if (file_no+r)%2:
                    order.reverse()
                for i in order:
                    t = process_time_ns()
                    run(funcs[i], group)
                    elapsed[i].append((process_time_ns()-t)/1e6)
                if r%8==7:
                    gc.collect()
            averages = list(map(mean,elapsed))
            saved = by.setdefault(label,[[] for f in funcs])
            for i,v in enumerate(averages):
                saved[i].extend(elapsed[i] if name=='public' else [v])
                sums[i] += v
            gc.collect()
        for i,v in enumerate(sums):
            totals[i].append(v)
    gc.enable()
    if name!='public':
        by['total'] = totals
    for kind,values in sorted(by.items()):
        print(kind, 'mean', *(round(mean(a),4) for a in values))
        print('  adjacent', *(interval([b-a for a,b in zip(x,y)]) for x,y in zip(values,values[1:])), flush=True)


if __name__ == '__main__':
    cpus = os.sched_getaffinity(0)
    if len(cpus)>1:
        os.execvp('taskset',['taskset','-c',str(max(cpus)),sys.executable,'-P','-s',*sys.argv])
    sys.monitoring.use_tool_id(3,'search calls')
    sys.monitoring.register_callback(3,sys.monitoring.events.PY_START,start)
    compare(sys.argv[1],int(sys.argv[2]),sys.argv[3:])
