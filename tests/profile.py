"""Report recursive entries by shape and remaining depth, outside timed runs."""
from collections import Counter, defaultdict
from pathlib import Path
import runpy
import sys
from time import process_time_ns

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reference import read


def shape(n, rows):
    sizes = list(map(int.bit_count, rows))
    counts = [sum(x >> i & 1 for x in rows) for i in range(n)]
    if min(counts)==max(counts):
        return 'fixed'+str(min(counts))
    if min(sizes)==max(sizes):
        return 'equal'+str(max(sizes))
    if max(sizes)-min(sizes)<=2:
        return 'narrow'
    return 'mixed'+str(max(sizes)//3)


def profile(program, files):
    solve = runpy.run_path(program)['solve']
    total = Counter()
    table = defaultdict(Counter)
    elapsed = Counter()
    def count(frame, event, arg):
        if event=='call' and frame.f_code.co_name in ('visit','tagged','tight','plain','search','last'):
            depths[frame.f_locals['d']] += 1
    for path in files:
        for n, rows in read(path):
            group = shape(n, rows)
            depths = Counter()
            start = process_time_ns()
            solve(n, rows)
            elapsed[group] += (process_time_ns()-start)/1e6
            sys.setprofile(count)
            solve(n, rows)
            sys.setprofile(None)
            table[group].update(depths)
            table[group]['cases'] += 1
            total.update(depths)
    print(program, len(files), 'batches', total.total(), total)
    for group in sorted(table, key=elapsed.get, reverse=True):
        data = table[group]
        print(group, round(elapsed[group],1), data.pop('cases'), data.total(),
              *[data[i] for i in range(1,9)])


if __name__ == '__main__':
    profile(sys.argv[1], sorted(Path('.work/tune').glob('*.in')))
