"""Exact minimum set cover by iterative deepening on projected row masks."""
import os


def solve(n, rows):
    """Bit-mask interface for the differential tests."""
    incident = [[] for _ in range(n)]
    for j, row in enumerate(rows):
        while row:
            i = row.bit_length() - 1
            incident[i].append(j)
            row ^= 1 << i
    return minimum(incident, list(map(int.bit_count, rows)))


def minimum(incident, sizes):
    if not all(incident):
        return -1
    n = len(incident)
    ranked = sorted(sizes, reverse=True)
    width = ranked[0]
    if width == n:
        return 1

    capacity = [0]
    for size in ranked:
        capacity.append(capacity[-1] + size)
        if capacity[-1] >= n:
            break
    lower = len(capacity) - 1
    capacity.extend([n] * (n - lower))

    # The highest uncovered bit always names the next pivot.
    incident.sort(key=lambda js: (len(js), sum(map(sizes.__getitem__, js))), reverse=True)
    rows = [0] * len(sizes)
    for i, js in enumerate(incident):
        bit = 1 << i
        for j in js:
            rows[j] |= bit

    full = (1 << n) - 1
    options = [None] * (n + 1)
    top = [0] * (n + 1)
    uniform = ranked[lower - 1] == width

    def build(p):
        # Above p every bit is already covered. Keep maximal projections only.
        prefix = (1 << p) - 1
        unique = {rows[j] & prefix for j in incident[p - 1]}
        choices = []
        for row in sorted(unique, key=int.bit_count, reverse=True):
            for keep in choices:
                if not row & keep:
                    break
            else:
                choices.append(prefix ^ row)
        options[p] = choices
        top[p] = p - choices[0].bit_count()
        if uniform:
            near[p] = [a for a in choices if a.bit_count() <= p - width + 1]
        return choices

    if uniform:
        # Full-size rows suffice to fill the lower bound's capacity.
        near = [None] * (n + 1)
        whole = set(rows)
        exact = [[] for _ in range(n + 1)]
        for row in whole:
            if row.bit_count() == width:
                exact[row.bit_length()].append(row)

        def tight(left, d):
            # No remaining capacity for overlap or short rows.
            if d == 1:
                return left in whole
            for row in exact[left.bit_length()]:
                if row & left == row and tight(left ^ row, d - 1):
                    return True
            return False

        def search(left, d, slack):
            p = left.bit_length()
            choices = options[p] or build(p)
            if slack == 1:
                choices = near[p]
            d -= 1
            cap = width * d
            if d == 1:
                for keep in choices:
                    rest = left & keep
                    size = rest.bit_count()
                    if size < width:
                        if not rest:
                            return True
                        q = rest.bit_length()
                        last = options[q] or build(q)
                        if size == width - 1:
                            last = near[q]
                        for mask in last:
                            if not rest & mask:
                                return True
                    elif size == width and rest in whole:
                        return True
            else:
                for keep in choices:
                    rest = left & keep
                    size = rest.bit_count()
                    if size < cap:
                        if not rest or search(rest, d, cap - size):
                            return True
                    elif size == cap and tight(rest, d):
                        return True
            return False

        for d in range(lower, n + 1):
            slack = width * d - n
            if slack == 0:
                if tight(full, d):
                    return d
            elif search(full, d, slack):
                return d

    def plain(left, d, caps):
        p = left.bit_length()
        choices = options[p] or build(p)
        d -= 1
        cap = caps[d]
        if d == 1:
            for keep in choices:
                rest = left & keep
                size = rest.bit_count()
                if size <= cap:
                    if not rest:
                        return True
                    q = rest.bit_length()
                    last = options[q] or build(q)
                    if size <= top[q]:
                        for mask in last:
                            if not rest & mask:
                                return True
        else:
            for keep in choices:
                rest = left & keep
                if rest.bit_count() <= cap and (not rest or plain(rest, d, caps)):
                    return True
        return False

    # Each oversized row gets one disjoint group for each unit above base.
    # A group's bit survives only until one of its elements is covered.
    base = ranked[min(lower + 7, len(rows) - 1)]
    hits = [0] * n
    tag = 1
    for row in rows:
        excess = row.bit_count() - base
        if excess > 0:
            groups = [tag << i for i in range(excess)]
            tag <<= excess
            j = 0
            while row:
                i = row.bit_length() - 1
                hits[i] |= groups[j % excess]
                row ^= 1 << i
                j += 1
    tags = tag - 1
    shift = tags.bit_length()
    small = [d * base for d in range(n + 1)]
    marked = [None] * (n + 1)

    def mark(p):
        masks = []
        prefix = (1 << p) - 1
        for keep in options[p] or build(p):
            x = prefix ^ keep
            killed = 0
            while x:
                i = x.bit_length() - 1
                killed |= hits[i]
                x ^= 1 << i
            masks.append((keep << shift) | (tags ^ killed))
        marked[p] = masks
        return masks

    def tagged(state, d):
        p = state.bit_length() - shift
        d -= 1
        limit = small[d] + shift
        cap = capacity[d]
        for mask in marked[p] or mark(p):
            child = state & mask
            # Count remaining elements plus retired groups in one operation.
            if (child ^ tags).bit_count() <= limit:
                rest = child >> shift
                if not rest:
                    return True
                if not child & tags:
                    if plain(rest, d, small):
                        return True
                elif rest.bit_count() <= cap:
                    if d == 2:
                        if plain(rest, d, capacity):
                            return True
                    elif tagged(child, d):
                        return True
        return False

    # A feasible cover supplies an upper bound. Try replacing two trailing
    # rows and one earlier row by just two rows.
    picked = []
    left = full
    while left:
        best = 0
        for row in rows:
            gain = (row & left).bit_count()
            if gain > best:
                winner, best = row, gain
        picked.append(winner)
        left &= ~winner
    upper = len(picked)
    if upper > lower:
        for i in range(upper - 2):
            left = full
            for j, row in enumerate(picked[:-2]):
                if i != j:
                    left &= ~row
            if not left or plain(left, 2, capacity):
                upper -= 1
                break

    for d in range(lower, upper):
        if d == 2:
            if plain(full, d, capacity):
                return d
        elif tagged((full << shift) | tags, d):
            return d
    return upper


def main():
    source = os.getenv('MAKEFUN_INPUT_DIR', '/input')
    dest = os.getenv('MAKEFUN_OUTPUT_DIR', '/output')
    name, = os.listdir(source)
    with open(source + '/' + name, 'rb') as f:
        lines = iter(f.read().splitlines())
    answers = []
    indexes = {str(i).encode(): i for i in range(40)}
    for _ in range(int(next(lines))):
        n, m = map(int, next(lines).split())
        incident = [[] for _ in range(n)]
        sizes = []
        for j in range(m):
            row = next(lines).split()[1:]
            sizes.append(len(row))
            for x in row:
                incident[indexes[x]].append(j)
        answers.append(str(minimum(incident, sizes)))
    with open(dest + '/' + name[:-3] + '.out', 'w') as f:
        f.write('\n'.join(answers) + '\n')


if __name__ == '__main__':
    main()
