"""Fit replay order to CPU spent on actual three-row extensions."""
import gc
import os
from pathlib import Path
from statistics import median
import sys
from time import process_time_ns

sys.path.insert(0,str(Path(__file__).resolve().parent))
from paired import batches,load


def trace(row):
    global start
    if row is None:
        start = process_time_ns()
    else:
        elapsed = process_time_ns()-start
        d,tail,live,entry,ok = row
        features = (tail.bit_count(),live.bit_count(),tail.bit_length(),entry[0])
        traces.setdefault(d,[]).append((features,ok,elapsed))


def price(data,weights):
    a,b,c = weights
    total = tries = 0
    for choices in data:
        order = sorted(choices,key=lambda t:16*t[0][0]-a*t[0][1]+b*t[0][2]+c*t[0][3])
        for features,ok,elapsed in order:
            total += elapsed
            tries += 1
            if ok:
                break
    return round(total/1e6,4),tries


if __name__ == '__main__':
    cpus = os.sched_getaffinity(0)
    if len(cpus)>1:
        os.execvp('taskset',['taskset','-c',str(max(cpus)),sys.executable,'-P','-s',*sys.argv])
    reps = int(sys.argv[1])
    solver = load('lab/levels.py,SECOND=0,LIMIT=10000').__globals__['minimum']
    solver.__globals__['TRACE'] = trace
    train = []
    validation = []
    all_cost = []
    one = many = solved = 0
    for index,batch in enumerate(batches('training')):
        target = train if index%4 else validation
        for label,cases in batch.items():
            if label.startswith('dense') or label=='small':
                continue
            for n,rows,answer in cases:
                observations = []
                gc.disable()
                for r in range(reps):
                    traces = {}
                    assert solver(n,rows)==answer
                    if not traces:
                        break
                    observations.append(traces)
                gc.collect(0)
                gc.enable()
                if observations:
                    for d,attempts in traces.items():
                        if len(attempts)>1:
                            many += 1
                        else:
                            one += 1
                        data = []
                        for i,(features,ok,_) in enumerate(attempts):
                            assert all(rep[d][i][:2]==(features,ok) for rep in observations)
                            data.append((features,ok,median(rep[d][i][2] for rep in observations)))
                        all_cost.append(data)
                        if any(t[1] for t in data):
                            solved += 1
                            if len(data)>1:
                                target.append(data)
    print('single, multiple, solved, fit, hold back',one,many,solved,len(train),len(validation))
    for budget in (1,2,4,8,16,32,10000):
        cost = hits = tries = 0
        for options in all_cost:
            for _,ok,cpu in options[:budget]:
                cost += cpu
                tries += 1
                if ok:
                    hits += 1
                    break
        print('limit',budget,'success',hits,'tries',tries,'ms',round(cost/1e6,3))
    grid = [(a,b,c) for a in range(-4,21) for b in range(-4,5) for c in range(-3,4)]
    fitted = sorted((price(train,w),w) for w in grid)
    simple = min(t for t in fitted if t[1][1:]==(0,0))
    for w in [(0,0,0),simple[1],fitted[0][1],(4,0,0),(8,0,0)]:
        print(w,price(train,w),price(validation,w))
