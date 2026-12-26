"""Compare using row group bits to visit only full-gain options."""
import os
import runpy

entry = runpy.run_path(os.path.join(os.path.dirname(__file__),'joined.py'))
normal = entry['minimum']
EXACT = 1
WITNESS = 1
SORT = 1
EXPAND = 4
DENSE = 9
DEPTH = 3
TIE = 1
DEGREE = 0


def solve(n, rows):
    return minimum(n, [[i for i in range(n) if r >> i & 1] for r in rows])


def minimum(n, points):
    sizes = sorted(map(len,points),reverse=True)
    if not sizes or sizes[0]-sizes[-1] > 2:
        return normal(n,points)
    width = sizes[0]
    if width == n:
        return 1
    scores = [0]*n
    for row in points:
        weight = len(row)+2
        for i in row:
            scores[i] += weight
    if not all(scores):
        return -1
    order = sorted(range(n),key=scores.__getitem__,reverse=True)
    caps = [0]
    for k in sizes:
        caps.append(caps[-1]+k)
        if caps[-1] >= n:
            break
    lower = len(caps)-1
    if sizes[lower-1] != width or lower < 3:
        return normal(n,points)
    caps.extend([n]*(n-lower))
    total = sum(sizes)
    dense = total >= DENSE*n
    floor = width-1
    base = [d*floor for d in range(n+1)]
    full = (1 << n)-1
    raw = [None]*(n+1)
    masks = raw.copy()
    choices = raw.copy()
    apart = [0]*(n+1)
    hit = [0]*n
    tag = 1
    for row in points:
        if len(row) == width:
            for i in row:
                hit[i] |= tag
            tag <<= 1
    groups = tag-1
    cover = [0]+[hit[i] for i in order]
    owners = [None]
    info = [None]*n
    for p,i in enumerate(order,1):
        bit = 1 << (p-1)
        table = raw[p] = {}
        info[i] = p,bit-1,table
        apart[p] = bit-1
        hit[i] = bit | (hit[i] << n)
    for row in points:
        x = 0
        for i in row:
            x |= hit[i]
        inv = full ^ (x & full)
        live = groups ^ (x >> n)
        if len(row) == width:
            owners.append((inv,live))
        for i in row:
            p,prefix,table = info[i]
            table[inv & prefix] = live
            apart[p] &= inv

    def build(p):
        table = raw[p]
        seq = sorted(table) if dense else table
        keep = []
        for a in sorted(seq,key=int.bit_count):
            for b in keep:
                if a & b == b:
                    break
            else:
                keep.append(a)
        choices[p] = keep
        masks[p] = [(a,table[a]) for a in keep]
        return masks[p]

    def pair(left,cap):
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

    def tight(left,d,live):
        nonlocal closest,witness
        p = left.bit_length()
        options = live & cover[p]
        if DEGREE and options & (options-1):
            q = (left ^ (1 << (p-1))).bit_length()
            other = live & cover[q]
            if other.bit_count() < options.bit_count():
                options = other
        if d == 3 and WITNESS and not options and closest > 2*width+1:
            for a,b in raw[p].items():
                rest = left & a
                if (count := rest.bit_count()) < closest:
                    closest = count
                    witness = rest,live & b
                    if count == 2*width+1:
                        break
        d -= 1
        while options:
            j = options.bit_length()
            a,b = owners[j]
            rest = left & a
            child = live & b
            if d == 1:
                if child & cover[rest.bit_length()]:
                    return True
            elif child.bit_count() >= d and tight(rest,d,child):
                return True
            if WITNESS and d == 2 and 2*width < closest:
                closest = 2*width
                witness = rest,child
            options ^= 1 << (j-1)
        return False

    def visit(left,d,live):
        nonlocal closest,witness
        p = left.bit_length()
        if d == 3:
            probe = left & apart[p]
            probe &= apart[probe.bit_length()]
            if probe & apart[probe.bit_length()]:
                return False
        if not choices[p]:
            build(p)
        d -= 1
        limit = base[d]
        cap = caps[d]
        if d == 2:
            for a,b in masks[p]:
                rest = left & a
                count = rest.bit_count()
                if count < closest:
                    closest = count
                    witness = rest,live & b
                if count <= cap:
                    child = live & b
                    if count <= limit+child.bit_count():
                        if not rest or pair(rest,width if child else floor):
                            return True
        elif live:
            for a,b in masks[p]:
                rest = left & a
                count = rest.bit_count()
                if count <= cap:
                    child = live & b
                    if count <= limit+child.bit_count():
                        if EXACT and count == d*width and d >= DEPTH:
                            if tight(rest,d,child):
                                return True
                        elif not rest or visit(rest,d,child):
                            return True
        else:
            for a in choices[p]:
                rest = left & a
                if rest.bit_count() <= limit and (not rest or visit(rest,d,0)):
                    return True
        return False

    starts = []
    witness = None
    expand = n >= 30 and total >= EXPAND*n
    for d in range(lower,n+1):
        preferred = None
        if starts:
            starts.sort(key=lambda t: t[0])
            preferred = starts[0][2]
            for _,(tail,live),entry in starts[:16]:
                if visit(tail,3,live):
                    return d
            starts.clear()
        elif witness and visit(witness[0],3,witness[1]):
            return d
        closest = n+1
        witness = None
        if expand and d >= 5:
            pending = []
            limit = base[d-2]
            cap = caps[d-2]
            for x,live in masks[n] or build(n):
                if x.bit_count() <= caps[d-1]:
                    q = x.bit_length()
                    for i,(a,b) in enumerate(masks[q] or build(q)):
                        rest = x & a
                        size = rest.bit_count()
                        if size <= cap:
                            child = live & b
                            k = child.bit_count()
                            if size <= limit+k:
                                pending.append((4*size-k,i*TIE,rest,child))
            if SORT:
                pending.sort()
            if preferred:
                pending.insert(0,pending.pop(pending.index(preferred)))
            for entry in pending:
                closest = n+1
                witness = None
                if not entry[2] or visit(entry[2],d-2,entry[3]):
                    return d
                if witness:
                    starts.append((closest,witness,entry))
        elif visit(full,d,groups):
            return d


if __name__ == '__main__':
    main = entry['main']
    main.__globals__['minimum'] = minimum
    main()
    os._exit(0)
