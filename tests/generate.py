"""Seeded approximations of the seven makers, calibrated in reference row trials."""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reference import exact, read

KINDS = ('sizes', 'chance', 'hidden', 'graph', 'fixed', 'figure', 'small')
RANGES = [(i, i) for i in (3, 4, 5, 6, 8)] + [(2, 6), (3, 7), (4, 8), (3, 9), (5, 10)]


def figure(r):
    kind = r.randrange(4)
    if kind == 0:
        q = r.choice([3, 5])
        n = q*q + q + 1
        rows = [{q*x + (a*x + b) % q for x in range(q)} | {q*q+a}
                for a in range(q) for b in range(q)]
        rows.extend({q*x+y for y in range(q)} | {n-1} for x in range(q))
        rows.append(set(range(q*q, n)))
    elif kind == 1:
        q, d = r.choice([(3, 3), (2, 5)])
        n = q ** d
        rows = [{x + (a - x // q**j % q)*q**j for j in range(d) for a in range(q)}
                for x in range(n)]
    elif kind == 2:
        # Bose triples over an odd cyclic group. Sample a subfamily to fit.
        q = r.choice([5, 7, 11, 13])
        n = 3*q
        rows = [{3*x, 3*x+1, 3*x+2} for x in range(q)]
        rows.extend({3*x+i, 3*y+i, 3*((x+y)*((q+1)//2) % q)+(i+1)%3}
                    for x in range(q) for y in range(x) for i in range(3))
        r.shuffle(rows)
        rows = rows[:60]
    else:
        n = 36
        moves = r.choice([{1, 2}, {0, 1}])
        rows = [{y for y in range(n) if x == y or
                 {abs(x//6-y//6), abs(x%6-y%6)} == moves} for x in range(n)]
    keep = r.sample(range(n), n-r.randrange(4))
    rows = [{j for j, x in enumerate(keep) if x in a}
            for a in r.sample(rows, len(rows)-r.randrange(3))]
    return len(keep), rows


def draw(r, kind, impossible):
    n, m = r.randint(38, 40), r.randint(60, 64)
    rows = []
    if kind == 'small':
        n, m = r.randint(2, 24), r.randint(2, 24)
        lo, hi = 1, n//2
    elif kind == 'sizes':
        lo, hi = r.choice(RANGES)
    elif kind == 'chance':
        p = r.randint(8, 24)/100
        rows = [{i for i in range(n) if r.random() < p} for _ in range(m)]
    elif kind == 'hidden':
        k = r.randint(5, 11)
        perm = r.sample(range(n), n)
        rows = [set(perm[i::k]) for i in range(k)]
        if r.randrange(2):
            rows[0].remove(perm[0])
            rows[0].add(perm[1])
        lo, hi = n//k, (n+k-1)//k
    elif kind == 'fixed':
        m = r.randint(42, 54)
        rows = [set() for _ in range(m)]
        count = r.randint(3, 6)
        for x in range(n):
            for a in r.sample(rows, count):
                a.add(x)
    elif kind == 'graph':
        d = r.randint(3, 7)
        edges = [(x, (x+h) % n) for x in range(n) for h in range(1, d//2+1)]
        if d % 2:
            edges.extend((x, x+n//2) for x in range(n//2))
        rows = [{x} for x in range(n)]
        for a, b in edges:
            rows[a].add(b)
            rows[b].add(a)
        for _ in range(5*len(edges)):
            i, j = r.sample(range(len(edges)), 2)
            a, b = edges[i]
            c, e = edges[j]
            if len({a,b,c,e}) == 4 and e not in rows[a] and b not in rows[c]:
                for x, y, z in ((a,b,e),(b,a,c),(c,e,b),(e,c,a)):
                    rows[x].remove(y)
                    rows[x].add(z)
                edges[i], edges[j] = (a,e), (c,b)
        lo = hi = d+1
    else:
        n, rows = figure(r)
        sizes = list(map(len, rows))
        for _ in range(m-len(rows)):
            rows.append(set(r.sample(range(n), r.choice(sizes))))
    while len(rows) < m:
        rows.append(set(r.sample(range(n), r.randint(lo, hi))))
    counts = [sum(x in a for a in rows) for x in range(n)]
    for x in range(n):
        if counts[x] == 0:
            extra = [(a,y) for a in rows for y in a if counts[y] >= 2]
            if extra:
                a, y = r.choice(extra)
                a.remove(y)
                counts[y] -= 1
            else:
                a = r.choice(rows)
            a.add(x)
            counts[x] = 1
    if impossible:
        x = r.randrange(n)
        for a in rows:
            if x in a:
                spare = sorted(set(range(n))-a)
                a.remove(x)
                if spare:
                    a.add(r.choice(spare))
    labels = r.sample(range(n), n)
    r.shuffle(rows)
    return n, [sum(1 << labels[i] for i in a) for a in rows]


def misses(r, n, rows, opt):
    full = (1 << n)-1
    for trial in range(21):
        have = 0
        order = rows.copy()
        if trial:
            r.shuffle(order)
        for _ in range(opt):
            have |= max(order, key=lambda a: (a | have).bit_count())
        if have == full:
            return False
    layer = [0]
    for _ in range(opt):
        layer = sorted({x | a for x in layer for a in rows}, key=int.bit_count, reverse=True)[:24]
    return full not in layer


def edges():
    cases = list(read('tests/examples/ex2-edges.in'))
    return [cases[i-1] for i in (22,15,26,38,17,13,37,3,6,24,28,16)]


def batch(r, hard=False, edge=False):
    count = 52 if edge else r.randint(52, 62)
    kinds = list(KINDS) + r.choices(KINDS, (24,19,16,12,19,6,4), k=count-7)
    result = []
    cost = 0
    goal = 4200000 if hard else 2150000
    for j, kind in enumerate(kinds):
        impossible = (j >= 7 and r.random() < .095)
        difficult = j == 7 and not impossible and kind != 'small'
        for attempt in range(120):
            case = draw(r, kind, impossible)
            try:
                answer, work = exact(*case, limit=460000)
            except OverflowError:
                continue
            if difficult and attempt < 25 and not misses(r, *case, answer):
                continue
            if not impossible and attempt < 12 and kind != 'small':
                target = (j+1)*goal/count
                if cost < target - goal*.08 and work < goal/count*.65:
                    continue
                if cost + work > target + goal*.10:
                    continue
            cost += work
            result.append(case)
            break
        else:
            raise RuntimeError(kind)
    if edge:
        result.extend(edges())
    r.shuffle(result)
    return cost, result


def write(r, path, data):
    with path.open('w') as f:
        print(len(data), file=f)
        for n, rows in data:
            print(n, len(rows), file=f)
            for row in rows:
                points = [i for i in range(n) if row >> i & 1]
                r.shuffle(points)
                print(len(points), *points, file=f)


if __name__ == '__main__':
    folder, seed, count = sys.argv[1:4]
    base = Path('.work') / folder
    base.mkdir(parents=True, exist_ok=True)
    for i in range(int(count)):
        r = random.Random(int(seed)+i)
        work, cases = batch(r, 'hard' in sys.argv, 'edges' in sys.argv)
        write(r, base / f'{i:02}.in', cases)
        print(folder, i, len(cases), work, flush=True)
