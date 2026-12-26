"""Paired CPU for original-order calls including setup. Time each file independently."""
import gc
import os
from pathlib import Path
from statistics import mean
import sys
from time import process_time_ns

sys.path.insert(0,str(Path(__file__).resolve().parent))
from bench import interval,compare,public
from compare import classify,load


def batches(folder):
    paths = public()[1:] if folder == 'public' else sorted(Path('.work',folder).glob('*.in'))
    assert paths
    for path in paths:
        data = iter(map(int,path.read_bytes().split()))
        expected = list(map(int,path.with_suffix('.out').read_bytes().split()))
        assert next(data) == len(expected)
        batch = {}
        for answer in expected:
            n,m = next(data),next(data)
            points = [[next(data) for i in range(next(data))] for j in range(m)]
            name = path.stem if folder=='public' else classify(n,points)
            batch.setdefault(name,[]).append((n,points,answer))
        yield batch


def run(func,cases):
    for n,rows,target in cases:
        actual = func(n,rows)
        if actual != target:
            raise AssertionError((n,rows,target,actual))


def enter(code,offset):
    global calls
    if code.co_name in ('search','pair','plain','tight','visit','finish'):
        calls += 1
    else:
        return sys.monitoring.DISABLE


def measure(data,folder,rounds,specs,labels,nodes):
    global calls
    print(folder,rounds,*specs,flush=True)
    funcs = [load(s).__globals__['minimum'] for s in specs]
    sums = [[0.0]*len(data) for f in funcs]
    monitor = sys.monitoring
    counts = [0,0]
    for name in labels:
        cases = [(j,b[name]) for j,b in enumerate(data) if name in b]
        if not cases:
            continue
        totals = [[],[]]
        entries = []
        if nodes:
            for i,func in enumerate(funcs):
                calls = 0
                monitor.set_events(3,monitor.events.PY_START)
                for _,group in cases:
                    run(func,group)
                monitor.set_events(3,0)
                entries.append(calls)
                counts[i] += calls
        gc.collect()
        gc.disable()
        for j,group in cases:
            times = [[],[]]
            for k in range(rounds):
                for i in ((0,1) if (j+k)%2 else (1,0)):
                    start = process_time_ns()
                    run(funcs[i],group)
                    times[i].append((process_time_ns()-start)/1e6)
                if k%32==31:
                    gc.collect(0)
            for i in range(2):
                avg = mean(times[i])
                totals[i].extend(times[i] if folder=='public' else [avg])
                sums[i][j] += avg
            gc.collect(0)
        gc.enable()
        print(name,sum(len(group) for _,group in cases),*entries,*(round(mean(t),4) for t in totals),
              interval([b-a for a,b in zip(*totals)]),flush=True)
    if folder != 'public':
        print('sum',*counts,*(round(mean(t),4) for t in sums),
              interval([b-a for a,b in zip(*sums)]),flush=True)


if __name__ == '__main__':
    cpus = os.sched_getaffinity(0)
    if len(cpus)>1:
        os.execvp('taskset',['taskset','-c',str(max(cpus)),sys.executable,'-P','-s',*sys.argv])
    folder,rounds,mode,*specs = sys.argv[1:]
    if folder=='process':
        for spec in specs[1:]:
            for path in public()[1:]:
                compare([Path(specs[0]),Path(spec)],path.stem,int(rounds),[path])
    else:
        sys.monitoring.use_tool_id(3,'solver entries')
        sys.monitoring.register_callback(3,sys.monitoring.events.PY_START,enter)
        data = list(batches(folder))
        names = sorted(set().union(*data)) if mode in ('all','steps','quick') else mode.split(',')
        base = specs[0]
        for spec in specs[1:]:
            measure(data,folder,int(rounds),[base,spec],names,mode in ('steps','all'))
            if mode=='steps':
                base = spec
