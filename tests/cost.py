"""Find the cost and mix of the budgets without instrumenting the entry."""
from pathlib import Path
import os
import sys
from time import process_time_ns
from statistics import mean
sys.path.insert(0,str(Path(__file__).resolve().parent))
from kinds import load,shape,public
from bench import interval


def groups(path):
    ans = list(map(int,path.with_suffix('.out').read_text().split()))
    nums = iter(map(int,path.read_text().split()))
    assert next(nums)==len(ans)
    buckets = {}
    for k in ans:
        n,m = next(nums),next(nums)
        rows = [[next(nums) for i in range(next(nums))] for j in range(m)]
        if k <= 1:
            continue
        kind = shape(n, [sum(1 << i for i in a) for a in rows])
        width = max(map(len,rows))
        slack = (k-1)*width-n
        if len(sys.argv)>3:
            kind = (kind, str(width) if kind[:5]=='equal' else str(sum(map(len,rows))//n))
        buckets.setdefault(kind,[]).append((n,rows,k,slack))
    return buckets


def time_group(function,cases):
    start = process_time_ns()
    for n,points,opt,s in cases:
        assert function(n,points)==opt
    return (process_time_ns()-start)*1e-6


if __name__=='__main__':
    if len(os.sched_getaffinity(0)) > 1:
        os.execvp('taskset',['taskset','-c',str(max(os.sched_getaffinity(0))),
                            sys.executable,'-P','-s',*sys.argv])
    funcs = [load(p).__globals__['minimum'] for p in ['lab/third.py',sys.argv[1]]]
    count = int(sys.argv[2])
    for file in public()[2:]:
        print(file.stem,flush=True)
        for name,cases in sorted(groups(file).items()):
            times = [[],[]]
            for rep in range(count):
                for i in ([1,0] if rep%2 else [0,1]):
                    times[i].append(time_group(funcs[i],cases))
            print(name,len(cases),[s for n,rows,k,s in cases],
                  round(mean(times[0]),3),round(mean(times[1]),3),
                  interval([b-a for a,b in zip(*times)]),flush=True)
