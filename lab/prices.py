"""Alternative small integer pricing rules."""
import os

mode = int(os.getenv('MODE','2'))
limit = int(os.getenv('LIMIT','90'))
bump = int(os.getenv('BUMP','0'))
cut = int(os.getenv('CUT','1'))
policy = int(os.getenv('POLICY','1'))
collect = None


def solve(n, rows):
    return minimum(n, [[i for i in range(n) if x >> i & 1] for x in rows])


def price_points(n, points, order, sizes, width):
    cap = width + bump
    budget = limit - n
    price = [1] * n
    room = [cap - k for k in sizes]
    through = [[] for _ in range(n)]
    for j, row in enumerate(points):
        for i in row:
            through[i].append(j)
    if policy == 0:
        seq = order[::-1]
    elif policy == 1:
        seq = sorted(range(n), key=lambda i: min(map(room.__getitem__, through[i])), reverse=True)
    elif policy == 2:
        seq = sorted(order, key=lambda i: min(map(room.__getitem__, through[i])))
    elif policy == 3:
        seq = sorted(order, key=lambda i: len(through[i]))
    else:
        seq = order[::-1]
    for iteration in range(mode):
        if policy == 4:
            seq.sort(key=lambda i: sum(1 for j in through[i] if room[j] == 1))
        for i in seq:
            if budget <= 0:
                return price
            inc = min(mode, budget) if policy >= 5 else 1
            for j in through[i]:
                if room[j] < inc:
                    inc = room[j]
                    if not inc:
                        break
            if inc:
                price[i] += inc
                budget -= inc
                for j in through[i]:
                    room[j] -= inc
        if policy >= 5:
            break
    return price


def minimum(n, points):
    scores = [0] * n
    sizes = []
    for row in points:
        size = len(row)
        sizes.append(size)
        for i in row:
            scores[i] += size + 2
    if not all(scores):
        return -1
    width = max(sizes)
    if width == n:
        return 1
    dense = sum(sizes) >= 9 * n
    order = sorted(range(n), key=scores.__getitem__, reverse=True)
    price = price_points(n, points, order, sizes, width)
    total = sum(price)
    full = (1 << total) - 1
    info = [None] * n
    raw = [None] * (total + 1)
    apart = [0] * (total + 1)
    p = 0
    for i in order:
        prefix = (1 << p) - 1
        p += price[i]
        block = ((1 << p) - 1) ^ prefix
        table = raw[p] = {}
        apart[p] = prefix
        info[i] = p, block, prefix, table
    lengths = []
    for row in points:
        x = 0
        for i in row:
            x |= info[i][1]
        lengths.append(x.bit_count())
        inv = full ^ x
        for i in row:
            p, block, prefix, table = info[i]
            table[inv & prefix] = None
            apart[p] &= inv
    lengths.sort(reverse=True)
    W = lengths[0]
    caps = [0]
    for size in lengths:
        caps.append(caps[-1] + size)
        if caps[-1] >= total:
            break
    lower = len(caps) - 1
    caps.extend([total] * (n - lower))
    if collect is not None:
        collect(total, W, caps)
    cache = [None] * (total + 1)
    masks = [None] * (total + 1)

    def build(p):
        seq = sorted(raw[p]) if dense else raw[p]
        keep = []
        for a in sorted(seq, key=int.bit_count):
            for b in keep:
                if a & b == b:
                    break
            else:
                keep.append(a)
        cache[p] = keep
        masks[p] = [(a, p - a.bit_count()) for a in keep]
        return masks[p]

    def pair(left):
        p = left.bit_length()
        probe = left & apart[p]
        if probe & apart[probe.bit_length()]:
            return False
        for a in cache[p] or raw[p]:
            rest = left & a
            if rest.bit_count() <= W:
                q = rest.bit_length()
                if not rest & apart[q]:
                    if not rest:
                        return True
                    for b in raw[q]:
                        if not rest & b:
                            return True
        return False

    def search(left, d, count):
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
        minimum_gain = count - cap
        if cut:
            for a, gain in masks[p] or build(p):
                if gain < minimum_gain:
                    break
                rest = left & a
                size = rest.bit_count()
                if size <= cap:
                    if not rest:
                        return True
                    if d == 2:
                        if pair(rest):
                            return True
                    elif search(rest, d, size):
                        return True
        else:
            if not cache[p]:
                build(p)
            for a in cache[p]:
                rest = left & a
                size = rest.bit_count()
                if size <= cap:
                    if not rest:
                        return True
                    if d == 2:
                        if pair(rest):
                            return True
                    elif search(rest, d, size):
                        return True
        return False

    for d in range(lower, n + 1):
        if d == 2:
            if pair(full):
                return d
        elif d >= 5 and dense and d * width - n >= 5:
            pending = []
            cap = caps[d - 2]
            for x, gain in masks[total] or build(total):
                if total - gain > caps[d - 1]:
                    continue
                q = x.bit_length()
                for i, (a, _) in enumerate(masks[q] or build(q)):
                    rest = x & a
                    size = rest.bit_count()
                    if size <= cap:
                        pending.append((size, i, rest))
            pending.sort()
            for size, i, rest in pending:
                if not rest or search(rest, d - 2, size):
                    return d
        elif search(full, d, total):
            return d


def main():
    import gc
    gc.disable()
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

