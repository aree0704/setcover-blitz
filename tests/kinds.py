"""Paired in-memory screens and separate recursive entry counts by shape."""
from collections import defaultdict
import os
from pathlib import Path
import runpy
import sys
from time import process_time_ns

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reference import read
from run_public import public
from bench import interval


def shape(n, rows):
    sizes = sorted(map(int.bit_count, rows), reverse=True)
    counts = [sum(1 for r in rows if r >> i & 1) for i in range(n)]
    if n < 25 or min(counts)==0 or sizes[0] == n:
        return 'easy'
    if min(counts)==max(counts):
        return 'fixed'
    if sizes[-1] == sizes[0]:
        return 'equal' + ('+' if sizes[0] >= 7 else '-')
    if sizes[0]-sizes[-1] <= 2:
        return 'close'
    return 'spread' + ('+' if sum(sizes) >= 10*n else '-')


nodes = 0


def count(code, offset):
    global nodes
    if code.co_name in ('tagged', 'tight', 'plain', 'search', 'visit', 'pair', 'packed'):
        nodes += 1
    else:
        return sys.monitoring.DISABLE


def load(spec):
    filename, *options = spec.split(',')
    ns = runpy.run_path(filename)
    for opt in options:
        name,value = opt.split('=')
        ns['solve'].__globals__[name] = int(value)
    return ns['solve']


def compare(paths, groups, reps):
    functions = [load(s) for s in paths]
    m = sys.monitoring
    print(' '.join(paths), flush=True)
    global nodes
    for kind, cases in groups.items():
        times = [[],[]]
        for j in range(reps):
            for i in (0,1) if j%2==0 else (1,0):
                func = functions[i]
                start = process_time_ns()
                answers = [func(*case) for case in cases]
                times[i].append((process_time_ns()-start)/1e6)
                if j==0 and i==0:
                    expected = answers
                assert expected==answers
        counts = []
        for func in functions:
            nodes = 0
            m.set_events(3,m.events.PY_START)
            for case in cases:
                func(*case)
            m.set_events(3,0)
            counts.append(nodes)
        print(kind,len(cases),*counts,*[round(sum(t)/reps,2) for t in times],
              interval([b-a for a,b in zip(*times)]),flush=True)


if __name__ == '__main__':
    cpu = max(os.sched_getaffinity(0))
    if len(os.sched_getaffinity(0)) > 1:
        os.execvp('taskset',['taskset','-c',str(cpu),sys.executable,'-P','-s',*sys.argv])
    sys.monitoring.use_tool_id(3, 'calls')
    sys.monitoring.register_callback(3,sys.monitoring.events.PY_START,count)
    files = public()[2:] + sorted(Path('.work/tune').glob('*.in'))
    groups = defaultdict(list)
    for file in files:
        for case in read(file):
            groups[shape(*case)].append(case)
    compare(sys.argv[1:3],groups,int(sys.argv[3]))
