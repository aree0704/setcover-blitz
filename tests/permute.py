"""Check invariance under relabeling, row order, and adding redundant rows."""
from pathlib import Path
from random import Random
import runpy
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reference import read


def equivalent(rng, n, rows, extend):
    labels = rng.sample(range(n), n)
    points = [[labels[i] for i in range(n) if row >> i & 1] for row in rows]
    if extend:
        if len(points) < 64:
            points.append([])
        while len(points) < 64:
            source = rng.choice(points)
            count = rng.randint(0,len(source)) if rng.randrange(2) else len(source)
            points.append(rng.sample(source,count))
    for row in points:
        rng.shuffle(row)
    rng.shuffle(points)
    return points


def check(folder, paths):
    solvers = [(p,runpy.run_path(p)['minimum']) for p in paths]
    files = sorted(Path('.work',folder).glob('*.in'))
    if not files:
        sys.exit('Missing inputs for '+folder)
    for mode in (False,True):
        rng = Random(114591 + mode)
        count = 0
        for path in files:
            answers = list(map(int,path.with_suffix('.out').read_text().split()))
            for index,((n,rows),optimum) in enumerate(zip(read(path),answers,strict=True)):
                points = equivalent(rng,n,rows,mode)
                for program,solve in solvers:
                    answer = solve(n, points)
                    if answer != optimum:
                        sys.exit((program, path, index, mode, optimum, answer))
                count += 1
        print(folder, 'pad to 64', mode, count, 'OK', len(solvers), 'versions',flush=True)


if __name__ == '__main__':
    check(sys.argv[1],sys.argv[2:] or ['main.py'])
