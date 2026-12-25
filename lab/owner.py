"""Branch on the owners of required bonus groups."""
import os


def solve(n, rows):
    return minimum(n, [[i for i in range(n) if x >> i & 1] for x in rows])


def minimum(n, points):
    scores = [0] * n
    sizes = []
    for row in points:
        size = len(row)
        sizes.append(size)
        weight = size + 2
        for i in row:
            scores[i] += weight
    if not all(scores):
        return -1
    sizes.sort(reverse=True)
    width = sizes[0]
    if width == n:
        return 1
    capacity = [0]
    for size in sizes:
        capacity.append(capacity[-1] + size)
        if capacity[-1] >= n:
            break
    lower = len(capacity) - 1
    capacity.extend([n] * (n - lower))
    floor = sizes[lower - 1] - 1
    if width - sizes[-1] >= spread and sum(sizes) >= density * n:
        floor = max(0, floor - drop)

    bits = [0] * n
    for p, i in enumerate(sorted(range(n), key=scores.__getitem__, reverse=True)):
        bits[i] = 1 << p
    full = (1 << n) - 1
    hits = [0] * n
    tag = 1
    for row in points:
        excess = len(row) - floor
        if excess == 1:
            for i in row:
                hits[i] |= tag
            tag <<= 1
        elif excess > 1:
            for j, i in enumerate(row):
                hits[i] |= tag << (j % excess)
            tag <<= excess
    groups = tag - 1
    raw = [{} for _ in range(n + 1)]
    apart = [(1 << p) - 1 for p in range(n + 1)]
    owner = [None]
    for row in points:
        x = killed = 0
        for i in row:
            x |= bits[i]
            killed |= hits[i]
        inv = full ^ x
        survives = groups ^ killed
        if len(row) > floor:
            owner.extend([(inv, survives)] * (len(row) - floor))
        for i in row:
            b = bits[i]
            p = b.bit_length()
            raw[p][inv & (b - 1)] = survives
            apart[p] &= inv
    masks = [None] * (n + 1)
    options = [None] * (n + 1)
    small = [floor * d for d in range(n + 1)]

    def build(p):
        table = raw[p]
        choices = []
        for a in sorted(table, key=int.bit_count):
            for b in choices:
                if a & b == b:
                    break
            else:
                choices.append(a)
        options[p] = choices
        masks[p] = [(a, table[a]) for a in choices]
        return choices

    def plain(left, d, caps):
        p = left.bit_length()
        probe = left & apart[p]
        if d == 2:
            if probe & apart[probe.bit_length()]:
                return False
            cap = caps[1]
            for a in options[p] or build(p):
                rest = left & a
                if rest.bit_count() <= cap:
                    q = rest.bit_length()
                    if not rest:
                        return True
                    if not rest & apart[q]:
                        for b in raw[q]:
                            if not rest & b:
                                return True
        else:
            needed = 1
            while probe:
                needed += 1
                if needed > d:
                    return False
                probe &= apart[probe.bit_length()]
            d -= 1
            cap = caps[d]
            for a in options[p] or build(p):
                rest = left & a
                if rest.bit_count() <= cap and (not rest or plain(rest, d, caps)):
                    return True
        return False

    def tagged(left, d, live, spare):
        p = left.bit_length()
        probe = left & apart[p]
        if d == 2:
            if probe & apart[probe.bit_length()]:
                return False
        else:
            needed = 1
            while probe:
                needed += 1
                if needed > d:
                    return False
                probe &= apart[probe.bit_length()]
        if spare < cutoff:
            choices = [owner[live.bit_length()]]
            extra = live
            for _ in range(spare):
                extra ^= 1 << (extra.bit_length()-1)
                choices.append(owner[extra.bit_length()])
        else:
            if not masks[p]:
                build(p)
            choices = masks[p]
        d -= 1
        cap = capacity[d]
        base = small[d]
        for a, survives in choices:
            rest = left & a
            count = rest.bit_count()
            if count <= cap:
                alive = live & survives
                bonuses = alive.bit_count()
                diff = base + bonuses - count
                if diff >= 0:
                    if not rest:
                        return True
                    if d == 1:
                        q = rest.bit_length()
                        if not rest & apart[q]:
                            for b in raw[q]:
                                if not rest & b:
                                    return True
                    elif not alive:
                        if plain(rest, d, small):
                            return True
                    elif diff < cutoff and diff < bonuses:
                        if tagged(rest, d, alive, diff):
                            return True
                    elif d == 2:
                        if plain(rest, d, capacity):
                            return True
                    elif tagged(rest, d, alive, cutoff):
                        return True
        return False

    for d in range(lower, n + 1):
        if d == 2:
            if plain(full, d, capacity):
                return d
        elif tagged(full, d, groups, cutoff):
            return d

spread = int(os.getenv('SPREAD','3'))
density = int(os.getenv('DENSITY','9'))
drop = int(os.getenv('DROP','1'))
cutoff = int(os.getenv('CUTOFF','2'))


def main():
    source = os.getenv('MAKEFUN_INPUT_DIR', '/input')
    dest = os.getenv('MAKEFUN_OUTPUT_DIR', '/output')
    name, = os.listdir(source)
    lookup = {str(i).encode(): i for i in range(65)}
    with open(source + '/' + name, 'rb') as f:
        stream = iter(map(lookup.__getitem__, f.read().split()))
    answers = []
    for _ in range(next(stream)):
        n = next(stream)
        rows = [[next(stream) for _ in range(next(stream))] for _ in range(next(stream))]
        answers.append(str(minimum(n, rows)))
    with open(dest + '/' + name[:-3] + '.out', 'w') as f:
        f.write('\n'.join(answers) + '\n')


if __name__ == '__main__':
    main()
    os._exit(0)

