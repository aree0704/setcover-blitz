"""Choose a linear start order using the work of failed prefixes."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from compare import data_for, load


def count(code, offset):
    global nodes
    if code.co_name in ('search','pair'):
        nodes += 1
    else:
        return sys.monitoring.DISABLE


def trace(item):
    global nodes
    if item is None:
        nodes = 0
        return
    d,(_,idx,rest,live),ok = item
    if d == answer:
        observed.append((rest.bit_count(),live.bit_count(),rest.bit_length(),idx,rest,live,ok,nodes))


def score(samples, w, g, p, idx):
    misses = cost = successful = 0
    for options in samples:
        seq = sorted((w*a-g*b+p*c+idx*i,i,r,l,ok,n) for a,b,c,i,r,l,ok,n in options)
        for *_,ok,n in seq:
            if ok:
                successful += n
                break
            misses += 1
            cost += n
    return cost, misses, successful


if __name__ == '__main__':
    sys.monitoring.use_tool_id(3,'prefix size')
    sys.monitoring.register_callback(3,sys.monitoring.events.PY_START,count)
    solve = load('lab/stages.py,FORCE=0').__globals__['minimum']
    solve.__globals__['TRACE'] = trace
    train = []
    test = []
    nodes = 0
    sys.monitoring.set_events(3,sys.monitoring.events.PY_START)
    for j,group in enumerate(data_for('training')):
        for kind,cases in group.items():
            if kind.startswith('dense'):
                continue
            for n,rows,answer in cases:
                observed = []
                assert solve(n,rows) == answer
                if len(observed) > 1 and any(t[-2] for t in observed):
                    (test if j%4==0 else train).append(observed)
    sys.monitoring.set_events(3,0)
    print('train/test systems and starts',len(train),len(test),sum(map(len,train)),sum(map(len,test)),flush=True)
    grid = [(w,g,p,i) for w in (4,8,12,16,24,32,48) for g in (0,1,2,3,4,6,8,12)
            for p in (-2,-1,0,1,2) for i in (-2,0,1,2,4)]
    fitted = [(score(train,*weights),weights) for weights in grid]
    for objective in (0,1,2):
        if objective == 2:
            result,w = min(fitted,key=lambda t: t[0][0]+t[0][2])
        else:
            result,w = min(fitted,key=lambda t: t[0][objective])
        print('fit', objective, w, result,score(test,*w))
    for w in ((4,1,0,0),(1,0,0,0),(8,1,0,0),(2,1,0,0)):
        print('fixed', w,score(train,*w),score(test,*w))
