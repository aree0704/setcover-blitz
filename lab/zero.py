"""Experimental duals that allow free points. Keep a pivot bit even for them."""
import os

level = int(os.getenv("LEVEL", "0"))
rounds = int(os.getenv("ROUNDS", "3"))
limit = int(os.getenv("LIMIT", "90"))
selection = int(os.getenv("SELECTION", "0"))
collect = None


def solve(n, rows):
    return minimum(n, [[i for i in range(n) if x >> i & 1] for x in rows])


def minimum(n, points):
    scores = [0] * n
    by = [[] for _ in range(n)]
    sizes = []
    for j,row in enumerate(points):
        k = len(row)
        sizes.append(k)
        for i in row:
            scores[i] += k + 2
            by[i].append(j)
    if not all(scores):
        return -1
    sizes.sort(reverse=True)
    width = sizes[0]
    if width == n:
        return 1
    dense = sum(sizes) >= 9 * n
    cover = 0
    for k in sizes:
        cover += k
        if cover >= n:
            break
    bound = max(1, k + level)
    order = sorted(range(n), key=scores.__getitem__, reverse=True)
    price = [0] * n
    room = [bound] * len(points)
    extra = limit - n
    candidates = order[::-1]
    if selection == 1:
        candidates.sort(key=lambda i:len(by[i]))
    if selection == 2:
        candidates.sort(key=lambda i:max(len(points[j]) for j in by[i]))
    for step in range(rounds):
        if step and extra <= 0:
            break
        for i in candidates:
            if step and extra <= 0:
                break
            for j in by[i]:
                if not room[j]:
                    break
            else:
                price[i] += 1
                if step:
                    extra -= 1
                for j in by[i]:
                    room[j] -= 1

    # Paid blocks carry their weight. A free block occupies one unpriced bit.
    total = sum(price)
    bits = total + price.count(0)
    full = (1 << bits) - 1
    info = [None] * n
    raw = [None] * (bits + 1)
    apart = [0] * (bits + 1)
    p = paid = 0
    for i in order:
        prefix = (1 << p) - 1
        p += price[i] or 1
        block = ((1 << p) - 1) ^ prefix
        if price[i]:
            paid |= block
        table = raw[p] = {}
        apart[p] = prefix
        info[i] = p, block, prefix, table
    lengths = []
    for row in points:
        x = 0
        for i in row:
            x |= info[i][1]
        lengths.append((x & paid).bit_count())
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
    lower = max(len(caps) - 1, 2)
    caps.extend([total] * n)
    if collect is not None:
        collect(total, W, caps)
    cache = [None] * (bits + 1)
    masks = [None] * (bits + 1)

    def build(p):
        table = raw[p]
        s = (paid & ((1 << p)-1)).bit_count()
        seq = [(s - (a & paid).bit_count(), a) for a in table]
        seq.sort(reverse=True)
        keep = []
        options = []
        for gain, a in seq:
            for b in keep:
                if a & b == b:
                    break
            else:
                keep.append(a)
                options.append((a,gain))
        cache[p] = keep
        masks[p] = options
        return options

    def pair(left):
        p = left.bit_length()
        probe = left & apart[p]
        if probe & apart[probe.bit_length()]:
            return False
        for a in cache[p] or raw[p]:
            rest = left & a
            if (rest & paid).bit_count() <= W:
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
        for a, gain in masks[p] or build(p):
            if gain < minimum_gain:
                break
            rest = left & a
            size = (rest & paid).bit_count()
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

