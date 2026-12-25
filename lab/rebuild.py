"""Budgeted rebuilding after the first row on large estimated subtrees."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import floor as baseline

threshold = 900


def solve(n, rows):
    return minimum(n, [[i for i in range(n) if x >> i & 1] for x in rows])


def reduce(rest, rows, budget):
    if not rest:
        return True
    keep = []
    for x in sorted({x & rest for x in rows}, key=int.bit_count, reverse=True):
        if x:
            for y in keep:
                if x & y == x:
                    break
            else:
                keep.append(x)
    bits = []
    while rest:
        bits.append(rest & -rest)
        rest &= rest-1
    points = [[i for i, bit in enumerate(bits) if bit & x] for x in keep]
    return attempt(len(bits), points, budget)


def minimum(n, points):
    if n < 30:
        return baseline.minimum(n, points)
    sizes = sorted(map(len,points), reverse=True)
    if sizes[0] == n:
        return 1
    scores = [0]*n
    counts = [0]*n
    for row in points:
        for i in row:
            scores[i] += len(row)+2
            counts[i] += 1
    p = min(range(n), key=scores.__getitem__)
    if not scores[p]:
        return -1
    lower = 1
    while sum(sizes[:lower]) < n:
        lower += 1
    estimate = (sum(sizes)/n)**(lower-2) / counts[p]
    if estimate < threshold:
        return baseline.minimum(n, points)
    rows = [sum(1 << i for i in row) for row in points]
    full = (1 << n)-1
    first = sorted({x for x in rows if x >> p & 1}, key=int.bit_count, reverse=True)
    for d in range(lower,n+1):
        cap = sum(sizes[:d-1])
        for x in first:
            rest = full ^ x
            if rest.bit_count() <= cap and reduce(rest, rows, d-1):
                return d


def attempt(n, points, budget):
    scores = [0]*n
    sizes = []
    for row in points:
        sizes.append(len(row))
        for i in row:
            scores[i] += len(row)+2
    sizes.sort(reverse=True)
    width = sizes[0]
    if width == n or budget >= n:
        return True
    if sum(sizes[:budget]) < n:
        return False
    caps = [0]
    for size in sizes:
        caps.append(caps[-1]+size)
        if caps[-1] >= n:
            break
    floor = sizes[len(caps)-2]-1
    caps.extend([n]*budget)
    hits = [0]*n
    tag = 1
    for row in points:
        excess = len(row)-floor
        if excess > 0:
            for j,i in enumerate(row):
                hits[i] |= tag << (j % excess)
            tag <<= excess
    groups = tag-1
    full = (1 << n)-1
    raw = [{} for _ in range(n+1)]
    apart = [(1 << p)-1 for p in range(n+1)]
    bits = [0]*n
    for p,i in enumerate(sorted(range(n), key=scores.__getitem__, reverse=True)):
        bits[i] = 1 << p
    for row in points:
        x = killed = 0
        for i in row:
            x |= bits[i]
            killed |= hits[i]
        inv = full ^ x
        for i in row:
            p = bits[i].bit_length()
            raw[p][inv & (bits[i]-1)] = groups ^ killed
            apart[p] &= inv
    masks = [None]*(n+1)
    choices = [None]*(n+1)
    small = [floor*d for d in range(budget+1)]

    def build(p):
        table = raw[p]
        keep = []
        for a in sorted(table, key=int.bit_count):
            for b in keep:
                if a & b == b:
                    break
            else:
                keep.append(a)
        choices[p] = keep
        masks[p] = [(a, table[a]) for a in keep]
        return masks[p]

    def pair(left, cap):
        p = left.bit_length()
        probe = left & apart[p]
        if probe & apart[probe.bit_length()]:
            return False
        for a in choices[p] or raw[p]:
            rest = left & a
            if rest.bit_count() <= cap:
                q = rest.bit_length()
                if not rest & apart[q]:
                    if not rest:
                        return True
                    for b in raw[q]:
                        if not rest & b:
                            return True
        return False

    def plain(left, d):
        p = left.bit_length()
        probe = left & apart[p]
        probe &= apart[probe.bit_length()]
        need = 2
        while probe:
            need += 1
            if need > d:
                return False
            probe &= apart[probe.bit_length()]
        if not choices[p]:
            build(p)
        d -= 1
        cap = small[d]
        if d == 2:
            for a in choices[p]:
                rest = left & a
                if rest.bit_count() <= cap and (not rest or pair(rest, floor)):
                    return True
        else:
            for a in choices[p]:
                rest = left & a
                if rest.bit_count() <= cap and (not rest or plain(rest, d)):
                    return True
        return False

    def tagged(left, d, live):
        p = left.bit_length()
        probe = left & apart[p]
        probe &= apart[probe.bit_length()]
        need = 2
        while probe:
            need += 1
            if need > d:
                return False
            probe &= apart[probe.bit_length()]
        d -= 1
        cap = caps[d]
        base = small[d]
        for a, b in masks[p] or build(p):
            rest = left & a
            count = rest.bit_count()
            if count <= cap:
                alive = live & b
                if count <= base + alive.bit_count():
                    if not rest:
                        return True
                    if d == 2:
                        if pair(rest, width if alive else floor):
                            return True
                    elif not alive:
                        if plain(rest, d):
                            return True
                    elif tagged(rest, d, alive):
                        return True
        return False

    if budget == 2:
        return pair(full, width)
    return tagged(full, budget, groups)


def main():
    source = os.getenv('MAKEFUN_INPUT_DIR', '/input')
    dest = os.getenv('MAKEFUN_OUTPUT_DIR', '/output')
    name, = os.listdir(source)
    lookup = {str(i).encode(): i for i in range(65)}
    with open(source + '/' + name, 'rb') as f:
        numbers = list(map(lookup.__getitem__, f.read().split()))
    answers = []
    pos = 1
    for _ in range(numbers[0]):
        n = numbers[pos]
        m = numbers[pos + 1]
        pos += 2
        rows = []
        for _ in range(m):
            stop = pos + numbers[pos] + 1
            rows.append(numbers[pos + 1:stop])
            pos = stop
        answers.append(str(minimum(n, rows)))
    with open(dest + '/' + name[:-3] + '.out', 'w') as f:
        f.write('\n'.join(answers) + '\n')


if __name__ == '__main__':
    main()
    os._exit(0)

