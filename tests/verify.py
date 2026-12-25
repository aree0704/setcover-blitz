"""Independent comparisons on exhaustive, random small and generated instances."""
import random
import runpy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate import KINDS, draw, edges, write
from reference import exact, read, unions


def large():
    base = Path('.work/verify')
    base.mkdir(parents=True, exist_ok=True)
    r = random.Random(405010)
    for batch in range(50):
        path = base / f'{batch}.in'
        ans = path.with_suffix('.out')
        if not path.exists() or not ans.exists():
            data = []
            answers = []
            for i in range(63):
                while True:
                    case = draw(r, KINDS[i%7], r.randrange(12)==0)
                    try:
                        a, steps = exact(*case, limit=750000)
                        break
                    except OverflowError:
                        pass
                data.append(case)
                answers.append(a)
            write(r, path, data)
            ans.write_text(''.join(f'{a}\n' for a in answers))
        else:
            data = list(read(path))
            answers = list(map(int, ans.read_text().split()))
        yield from zip(data, answers, strict=True)
    for case in edges():
        yield case, exact(*case)[0]


def families():
    for n in range(1, 5):
        for family in range(1 << (1 << n)):
            rows = [i for i in range(1 << n) if family >> i & 1]
            yield (n, rows), unions(n, rows)


def small():
    r = random.Random(427123)
    for i in range(100000):
        n = r.randint(5, 9)
        rows = []
        for _ in range(r.randint(1, 12)):
            x = r.randrange(1 << n)
            if rows and r.random() < .55:
                x = r.choice(rows)
                if r.random() < .68:
                    x ^= 1 << r.randrange(n)
            rows.append(x)
        yield (n, rows), unions(n, rows)


def load(path):
    for name in ('core', 'combo', 'budget', 'plain'):
        sys.modules.pop(name, None)
    return path, runpy.run_path(path)['solve']


if __name__ == '__main__':
    if sys.argv[1:] == ['prepare']:
        print(sum(1 for _ in large()))
        sys.exit()
    versions = [load(p) for p in sys.argv[1:] or ['main.py']]
    for suite in (families, small, large):
        for i, (case, expect) in enumerate(suite(), 1):
            for path, solve in versions:
                got = solve(*case)
                if got != expect:
                    sys.exit(f'{path}: {case} expected {expect}, got {got}')
        print(suite.__name__, i, 'OK', len(versions), 'versions', flush=True)
