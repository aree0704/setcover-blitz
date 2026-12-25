"""Minimum set cover with iterative deepening and projected choices."""
import os


def solve(n, rows):
    return minimum(n, [[i for i in range(n) if x >> i & 1] for x in rows])


cutoff = int(os.getenv('CUTOFF','24'))
wide = int(os.getenv('WIDE','13'))
priority = int(os.getenv('PRIORITY','0'))
pivot = int(os.getenv('PIVOT','0'))
reorder = int(os.getenv('REORDER','1'))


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
    sizes.sort(reverse=True)
    width = sizes[0]
    if width == n:
        return 1
    caps = [0]
    for size in sizes:
        caps.append(caps[-1] + size)
        if caps[-1] >= n:
            break
    lower = len(caps) - 1
    caps.extend([n] * (n - lower))
    total = sum(sizes)
    dense = total >= 9 * n
    spread = width - sizes[-1]
    floor = sizes[lower-1] - 1
    if floor and spread >= 3 and dense:
        floor -= 1
    hits = [0] * n
    tag = 1
    for row in points:
        extra = len(row) - floor
        if extra == 1:
            for i in row:
                hits[i] |= tag
            tag <<= 1
        elif extra > 1:
            for j, i in enumerate(row):
                hits[i] |= tag << (j % extra)
            tag <<= extra
    groups = tag - 1
    full = (1 << n) - 1
    raw = [{} for _ in range(n + 1)]
    apart = [(1 << p) - 1 for p in range(n + 1)]
    order = sorted(range(n), key=scores.__getitem__, reverse=True)
    info = [None] * n
    for p, i in enumerate(order, 1):
        bit = 1 << (p - 1)
        info[i] = p, bit, bit - 1, hits[i], raw[p]
    for row in points:
        x = killed = 0
        for i in row:
            p, bit, prefix, hit, table = info[i]
            x |= bit
            killed |= hit
        inv = full ^ x
        survives = groups ^ killed
        for i in row:
            p, bit, prefix, hit, table = info[i]
            table[inv & prefix] = survives
            apart[p] &= inv
    masks = [None] * (n + 1)
    choices = [None] * (n + 1)
    small = [floor * d for d in range(n + 1)]

    def build(p):
        table = raw[p]
        seq = sorted(table) if dense else table
        ordered = sorted(seq, key=int.bit_count)
        if p >= cutoff and width >= wide:
            keep = ordered
        else:
            keep = []
            for a in ordered:
                for b in keep:
                    if a & b == b:
                        break
                else:
                    keep.append(a)
        choices[p] = keep
        masks[p] = [(a, table[a]) for a in keep]
        return masks[p]

    def pair(left, cap):
        nonlocal closest
        size = left.bit_count()
        if size < closest:
            closest = size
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

    preferred = None
    closest = n + 1
    expand = n >= 30 and total >= 6 * n
    for d in range(lower, n + 1):
        if d == 2:
            if pair(full, width):
                return d
        elif d >= 5 and expand:
            rank = dense and d * width - n >= 5
            cap = caps[d - 2]
            base = small[d - 2]
            pending = []
            for j,(x, live) in enumerate(masks[n] or build(n)):
                if x.bit_count() > caps[d - 1]:
                    continue
                q = x.bit_length()
                for i, (a, b) in enumerate(masks[q] or build(q)):
                    rest = x & a
                    size = rest.bit_count()
                    if size <= cap:
                        child = live & b
                        if size <= base + child.bit_count():
                            pending.append((size, i, rest, child, j))
            if rank or (pivot and d > lower):
                if priority == 0:
                    pending.sort()
                elif priority == 1:
                    pending.sort(key=lambda t:(t[0],t[2]))
                elif priority == 2:
                    pending.sort(key=lambda t:(t[0],t[1]+t[4]))
                elif priority == 3:
                    pending.sort(key=lambda t:(t[0],-t[3].bit_count()))
                elif priority == 4:
                    pending.sort(key=lambda t:(t[0],t[1]))
                elif priority == 5:
                    pending.sort(key=lambda t:(t[0],t[1],-t[3].bit_count()))
                elif priority == 6:
                    pending.sort(key=lambda t:(t[0],t[1]+t[4],t[2]))
                elif priority == 7:
                    pending.sort(key=lambda t:(t[0],t[2].bit_length(),t[1]))
                elif priority == 8:
                    pending.sort(key=lambda t:(t[0]+t[1],t[2]))
            if preferred and reorder:
                pending.insert(0,pending.pop(pending.index(preferred)))
            closest = n + 1
            preferred = None
            for entry in pending:
                size, i, rest, child, j = entry
                if not rest:
                    return d
                before = closest
                if child:
                    if tagged(rest, d - 2, child):
                        return d
                elif plain(rest, d - 2):
                    return d
                if closest < before:
                    preferred = entry
        elif tagged(full, d, groups):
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

