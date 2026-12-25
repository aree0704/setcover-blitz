"""Independent solver. Retain input numbering. Count tried rows for batch sizing."""
from pathlib import Path


def read(path):
    with Path(path).open() as f:
        for _ in range(int(next(f))):
            n, m = map(int, next(f).split())
            yield n, [sum(1 << i for i in list(map(int, next(f).split()))[1:])
                      for _ in range(m)]


def exact(n, rows, limit=None):
    full = (1 << n) - 1
    rows = sorted(set(rows), key=int.bit_count, reverse=True)
    by = []
    for i in range(n):
        bit = 1 << i
        candidates = [r for r in rows if bit & r]
        if not candidates:
            return -1, 0
        by.append((len(candidates), bit, candidates))
    by.sort()
    steps = 0
    sizes = list(map(int.bit_count, rows))
    capacity = [sum(sizes[:i]) for i in range(n + 1)]

    def search(have, start, budget):
        nonlocal steps
        if have == full:
            return True
        if n - have.bit_count() > capacity[budget]:
            return False
        if limit and steps > limit:
            raise OverflowError
        while by[start][1] & have:
            start += 1
        for r in by[start][2]:
            steps += 1
            if search(have | r, start + 1, budget - 1):
                return True
        return False

    for d in range(1, n + 1):
        if search(0, 0, d):
            return d, steps


def unions(n, rows):
    best = {0: 0}
    for r in rows:
        for x, cost in list(best.items()):
            y = x | r
            if best.get(y, 100) > cost + 1:
                best[y] = cost + 1
    return best.get((1 << n) - 1, -1)


if __name__ == '__main__':
    for p in sorted(Path('tests/examples').glob('*.in')):
        values = [exact(*case) for case in read(p)]
        assert [a for a, _ in values] == list(map(int, p.with_suffix('.out').read_text().split()))
        print(p.name, sum(s for _, s in values), sorted(s for _, s in values)[-10:])
