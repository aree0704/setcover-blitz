"""Break down the price of the three bounds with data from the same instances."""
from collections import defaultdict
from pathlib import Path
import os
from statistics import mean
import sys
from time import process_time_ns

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kinds import load, shape, read, public
from bench import interval

nodes = 0


def monitor(code, offset):
    global nodes
    if code.co_name in ('plain','tagged','tight','visit','pair','search','packed'):
        nodes += 1
    else:
        return sys.monitoring.DISABLE


def data():
    cases = defaultdict(list)
    for path in public()[2:] + sorted(Path('.work/tune').glob('*.in')):
        answers = list(map(int,path.with_suffix('.out').read_text().split()))
        for (n, rows), opt in zip(read(path),answers,strict=True):
            if opt <= 1:
                continue
            points = [[i for i in range(n) if row >> i & 1] for row in rows]
            cases[shape(n, rows)].append((n,points,opt))
    return cases


def measure(specs, cases, repeats):
    global nodes
    m = sys.monitoring
    functions = [load(p).__globals__ for p in specs]
    for name, group in cases.items():
        costs = [[] for _ in specs]
        for t in range(repeats):
            for i in ([0,1] if t%2==0 else [1,0]):
                solver = functions[i]['minimum']
                start = process_time_ns()
                for n,points,opt in group:
                    assert solver(n,points) == opt
                costs[i].append((process_time_ns()-start)/1e6)
        print(name,len(group),'diff',interval([b-a for a,b in zip(*costs)]))
        for i,ns in enumerate(functions):
            solver = ns['minimum']
            slack = []
            normalized = []
            bits = []
            def observe(total, maximum, caps):
                slack.append((opt-1)*maximum-total)
                normalized.append(slack[-1]/maximum)
                bits.append(total)
            ns['collect'] = observe
            nodes = 0
            m.set_events(3,m.events.PY_START)
            for n,points,opt in group:
                before = len(slack)
                assert solver(n,points) == opt
                if len(slack) == before:
                    observe(n, max(map(len,points)), [])
            m.set_events(3,0)
            ns['collect'] = None
            cost = mean(costs[i])
            print(i,'bits',round(mean(bits),2),'slack',round(mean(slack),2),
                  'rows',round(mean(normalized),3),'nodes',nodes,
                  'ms',round(cost,3),'ns/node',round(1e6*cost/max(nodes,1)),flush=True)


if __name__ == '__main__':
    if len(os.sched_getaffinity(0)) > 1:
        os.execvp('taskset',['taskset','-c',str(max(os.sched_getaffinity(0))),
                              sys.executable,'-P','-s',*sys.argv])
    sys.monitoring.use_tool_id(3,'search calls')
    sys.monitoring.register_callback(3,sys.monitoring.events.PY_START,monitor)
    measure(sys.argv[1:3],data(),int(sys.argv[3]))
