"""Per-kind search counts, CPU and paired changes against the frozen entry."""
import os
from pathlib import Path
from statistics import mean
import sys
from time import process_time_ns

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kinds import load, shape, public, read
from bench import interval


def groups(path):
    expected = list(map(int, path.with_suffix('.out').read_bytes().split()))
    data = {}
    numbers = iter(map(int, path.read_bytes().split()))
    assert next(numbers) == len(expected)
    for answer in expected:
        n, m = next(numbers), next(numbers)
        rows = [[next(numbers) for _ in range(next(numbers))] for _ in range(m)]
        if answer > 1:
            kind = shape(n, [sum(1 << i for i in row) for row in rows])
            data.setdefault(kind, []).append((n, rows, answer))
    return data


def run(solve, data):
    for n, rows, want in data:
        got = solve(n, rows)
        if want != got:
            raise ValueError(n, rows, want, got)


def count(code, offset):
    global nodes
    if code.co_name in counted:
        nodes += 1
    else:
        return sys.monitoring.DISABLE


def trial(data, labels, rounds):
    global nodes, counted
    funcs = [load(path).__globals__['minimum'] for path in labels]
    print(' '.join(labels), 'files', len(data), 'pairs', rounds, flush=True)
    calls = {}
    for idx, solve in enumerate(funcs):
        counted = {'search','pair','packed','visit','triple','plain','tight'}
        if 'packed' in solve.__code__.co_cellvars:
            counted.remove('pair')
        for group in data:
            for label, cases in group.items():
                nodes = 0
                sys.monitoring.set_events(3,sys.monitoring.events.PY_START)
                run(solve,cases)
                sys.monitoring.set_events(3,0)
                calls.setdefault(label,[0,0])[idx] += nodes
    print('nodes',calls,flush=True)
    if not rounds:
        return
    by = {}
    diff = []
    for j,group in enumerate(data):
        change = 0
        for label,cases in group.items():
            times = [[],[]]
            for k in range(rounds):
                for idx in ([0,1] if (k+j)%2 else [1,0]):
                    start = process_time_ns()
                    run(funcs[idx], cases)
                    times[idx].append((process_time_ns()-start)*1e-6)
            a,b = map(mean, times)
            by.setdefault(label,[]).append((len(cases),a,b))
            change += b-a
        diff.append(change)
    for label,vals in sorted(by.items()):
        num,a,b = map(sum,zip(*vals))
        old,new = calls[label]
        print(label,num,old,new,round(a*1e6/max(1,old)),round(b*1e6/max(1,new)),
              round(a,3),round(b,3),interval([v-u for _,u,v in vals]))
    print('change',interval(diff),flush=True)


if __name__ == '__main__':
    if len(os.sched_getaffinity(0)) > 1:
        os.execvp('taskset',['taskset','-c',str(max(os.sched_getaffinity(0))),
                            sys.executable,'-P','-s',*sys.argv])
    sys.monitoring.use_tool_id(3,'solver calls')
    sys.monitoring.register_callback(3,sys.monitoring.events.PY_START,count)
    folder,reps,*specs = sys.argv[1:]
    files = sorted((Path('.work') / folder).glob('*.in'))
    if folder=='tune':
        files = public()[2:] + files
    assert files
    data = [groups(p) for p in files]
    for spec in specs:
        trial(data,['lab/third.py',spec],int(reps))
