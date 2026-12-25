"""Paired timing over instances grouped by broad input characteristics."""
from collections import defaultdict
import os
from pathlib import Path
from statistics import mean
import sys
from time import process_time_ns

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kinds import load, read, shape
from bench import interval


def partition(path):
    groups = defaultdict(list)
    answers = list(map(int, path.with_suffix('.out').read_text().split()))
    for (n,rows),answer in zip(read(path),answers,strict=True):
        label = shape(n,rows)
        points = [[i for i in range(n) if x >> i & 1] for x in rows]
        groups[label].append((n,points,answer))
    return groups


def time_cases(solver, cases):
    t = process_time_ns()
    for n,points,opt in cases:
        result = solver(n,points)
        if result != opt:
            sys.exit(f'Expected {opt} got {result} on {n} {points}')
    return (process_time_ns()-t)/1e6


def compare(data, reps, include, a, b):
    functions = [load(p).__globals__['minimum'] for p in (a,b)]
    totals = defaultdict(list)
    pairs = []
    for index, groups in enumerate(data):
        diff = 0
        for label, cases in groups.items():
            if include != 'all' and label not in include:
                continue
            samples = [[],[]]
            for t in range(reps):
                for i in ([0,1] if (t+index)%2==0 else [1,0]):
                    samples[i].append(time_cases(functions[i], cases))
            x,y = map(mean,samples)
            totals[label].append((x,y))
            diff += y-x
        pairs.append(diff)
    print(a,b, 'total difference', interval(pairs))
    for label, items in sorted(totals.items()):
        print(label, len(items),round(mean(x for x,y in items),3),
              round(mean(y for x,y in items),3),interval([y-x for x,y in items]))
    sys.stdout.flush()


if __name__ == '__main__':
    if len(os.sched_getaffinity(0)) > 1:
        os.execvp('taskset',['taskset','-c',str(max(os.sched_getaffinity(0))),
                              sys.executable,'-P','-s',*sys.argv])
    folder, reps, labels, base, *trials = sys.argv[1:]
    data = [partition(p) for p in sorted((Path('.work')/folder).glob('*.in'))]
    if not data:
        sys.exit('Missing batch directory')
    print(len(data), 'batches', reps, 'repetitions', flush=True)
    for trial in trials:
        compare(data,int(reps),labels,base,trial)
