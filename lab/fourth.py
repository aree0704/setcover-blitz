"""Exact minimum set cover."""
import os


def solve(n, rows):
    return minimum(n, [[i for i in range(n) if row >> i & 1] for row in rows])



def gain_cover(n, points, order, width, lower):
    step = width.bit_length()+1
    guard = 1 << (step-1)
    length = step*len(points)
    unit = ((1 << length)-1)//(2*guard-1)
    flags = unit*guard
    add = [unit*(guard-k) for k in range(width+1)]
    full = (1 << n)-1
    pos = [0]*n
    for p,i in enumerate(order):
        pos[i] = 1 << p
    ranked = []
    for row in points:
        x = 0
        for i in row:
            x |= pos[i]
        ranked.append((len(row),x,row))
    inc = [0]*(n+1)
    inverse = [0]*(length+1)
    keep = [0]*(length+1)
    rows = [[] for _ in inc]
    bit = 1
    for k,mask,row in sorted(ranked):
        a = full ^ mask
        j = bit.bit_length()+step-1
        inverse[j] = a
        keep[j] = flags ^ (guard*bit)
        for i in row:
            p = pos[i].bit_length()
            inc[p] |= bit
            rows[p].append(a)
        bit <<= step
    root = sum(inc)
    lanes = [x*guard for x in inc]
    delta = {}

    def search(left,size,d,gain,allowed,top):
        slack = d*top - size
        level = top
        marks = (gain + add[level]) & allowed
        while (k := marks.bit_count()) < d:
            slack -= d-k
            if slack < 0:
                return False
            level -= 1
            if not k:
                top = level
            if not level:
                break
            marks = (gain + add[level]) & allowed
        if level-slack > 1:
            allowed = marks if not slack else (gain + add[level-slack]) & allowed
        options = lanes[left.bit_length()] & allowed
        high = (gain + add[(size+d-1)//d]) & allowed
        if high.bit_count() < options.bit_count():
            options = high
        d -= 1
        while options:
            j = options.bit_length()
            options &= keep[j]
            allowed &= keep[j]
            rest = left & inverse[j]
            if not rest:
                return True
            x = left ^ rest
            loss = delta.get(x)
            if loss is None:
                y = x
                loss = 0
                while y:
                    p = y.bit_length()
                    loss += inc[p]
                    y ^= 1 << (p-1)
                delta[x] = loss
            child = gain-loss
            count = rest.bit_count()
            if d == 2:
                high = (child + add[(count+1)>>1]) & allowed
                while high:
                    t = high.bit_length()
                    tail = rest & inverse[t]
                    if not tail:
                        return True
                    for inv in rows[tail.bit_length()]:
                        if not inv & tail:
                            return True
                    high &= keep[t]
            elif search(rest,count,d,child,allowed,top):
                return True
        return False

    for d in range(lower,n+1):
        if search(full,n,d,root,flags,width):
            return d

def minimum(n, points):
    scores = [0] * n
    sizes = []
    for row in points:
        k = len(row)
        sizes.append(k)
        for i in row:
            scores[i] += k + 2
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
    order = sorted(range(n), key=scores.__getitem__, reverse=True)

    total = sum(sizes)
    dense = total >= 9*n
    spread = width - sizes[-1]

    if total >= 9*n and spread >= 3 and lower >= 3:
        return gain_cover(n,points,order,width,lower)

    floor = sizes[lower-1] - 1
    if floor and spread >= 3 and dense:
        floor -= 1
    bits = n
    price = [1] * n
    if total <= 6*n and 2*len(points) <= 3*n and spread >= 3 and lower*width-n >= 3:
        room = []
        by = [[] for _ in order]
        for j,row in enumerate(points):
            room.append(width + 1 - len(row))
            for i in row:
                by[i].append(j)
        for _ in range(2):
            for i in reversed(order):
                if bits == 90:
                    break
                for j in by[i]:
                    if not room[j]:
                        break
                else:
                    for j in by[i]:
                        room[j] -= 1
                    bits += 1
                    price[i] += 1
        if bits >= (lower-1) * (width+1):
            width += 1
            floor = width
            lower = max(lower, (bits+width-1)//width)
        else:
            price = [1] * n
            bits = n

    hits = [0] * n
    tag = 1
    if floor < width:
        for row in points:
            extra = len(row) - floor
            if extra == 1:
                for i in row:
                    hits[i] |= tag
                tag <<= 1
            elif extra > 1:
                for j,i in enumerate(row):
                    hits[i] |= tag << (j % extra)
                tag <<= extra
    groups = tag - 1
    full = (1 << bits) - 1
    raw = [None] * (bits + 1)
    apart = [0] * (bits + 1)
    info = [None] * n
    p = prefix = 0
    for i in order:
        p += price[i]
        end = (1 << p) - 1
        table = raw[p] = {}
        apart[p] = prefix
        info[i] = p, end ^ prefix, prefix, hits[i], table
        prefix = end
    for row in points:
        x = killed = 0
        for i in row:
            p, block, prefix, hit, table = info[i]
            x |= block
            killed |= hit
        inv = full ^ x
        survives = groups ^ killed
        for i in row:
            p, block, prefix, hit, table = info[i]
            table[inv & prefix] = survives
            apart[p] &= inv
    masks = [None] * (bits + 1)
    choices = [None] * (bits + 1)
    small = [floor * d for d in range(n + 1)]

    def build(p):
        table = raw[p]
        seq = sorted(table) if dense else table
        ordered = sorted(seq, key=int.bit_count)
        if p >= 24 and width >= 13:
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
        if groups:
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

    use_apart = not groups or spread>=3

    def search(left,d,live):
        nonlocal witness,closest
        p = left.bit_length()
        if use_apart:
            probe = left & apart[p]
            probe &= apart[probe.bit_length()]
            need = 2
            while probe:
                need += 1
                if need>d:
                    return False
                probe &= apart[probe.bit_length()]
        if not choices[p]:
            build(p)
        d -= 1
        base = small[d]

        if d == 2:
            if live:
                cap = caps[2]
                for a,b in masks[p]:
                    rest = left & a
                    count = rest.bit_count()
                    if count < closest:
                        closest = count
                        witness = rest, live & b
                    if count <= cap:
                        child = live & b
                        if count <= base + child.bit_count():
                            if not rest or pair(rest, width if child else floor):
                                return True
            else:
                for a in choices[p]:
                    rest = left & a
                    count = rest.bit_count()
                    if count < closest:
                        closest = count
                        witness = rest, 0
                    if count <= base and (not rest or pair(rest, floor)):
                        return True
        elif live:
            cap = caps[d]
            for a,b in masks[p]:
                rest = left & a
                count = rest.bit_count()
                if count <= cap:
                    child = live & b
                    if count <= base + child.bit_count() and (not rest or search(rest,d,child)):
                        return True
        else:
            for a in choices[p]:
                rest = left & a
                if rest.bit_count() <= base and (not rest or search(rest,d,0)):
                    return True
        return False

    closest = bits + 1
    witness = None
    starts = []
    expand = groups and n >= 30 and total >= 6*n
    for d in range(lower,n+1):
        preferred = None
        if starts:
            starts.sort(key=lambda t: t[0])
            preferred = starts[0][2]
            for size,(tail,live),entry in starts[:16]:
                if search(tail,3,live):
                    return d
            starts.clear()
        elif witness and search(witness[0],3,witness[1]):
            return d
        closest = bits + 1
        witness = None
        if d == 2:
            if pair(full,width):
                return d
        elif d >= 5 and expand:
            cap = caps[d-2]
            base = small[d-2]
            pending = []
            for x,live in masks[n] or build(n):
                if x.bit_count() <= caps[d-1]:
                    q = x.bit_length()
                    for i,(a,b) in enumerate(masks[q] or build(q)):
                        rest = x & a
                        size = rest.bit_count()
                        if size <= cap:
                            child = live & b
                            if size <= base + child.bit_count():
                                pending.append((size,i,rest,child))
            if dense and d*width-n >= 5:
                pending.sort()
            if preferred:
                pending.insert(0,pending.pop(pending.index(preferred)))
            for entry in pending:
                closest = n + 1
                witness = None
                if not entry[2] or search(entry[2],d-2,entry[3]):
                    return d
                if witness:
                    starts.append((closest,witness,entry))
        elif search(full,d,groups):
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
        n, m = numbers[pos], numbers[pos + 1]
        pos += 2
        points = []
        for _ in range(m):
            end = pos + numbers[pos] + 1
            points.append(numbers[pos + 1:end])
            pos = end
        answers.append(str(minimum(n, points)))
    with open(dest + '/' + name[:-3] + '.out', 'w') as f:
        f.write('\n'.join(answers) + '\n')


if __name__ == '__main__':
    main()
    os._exit(0)
