"""Measure ranked starts, tie breaking and setup for short or regular rows."""
import os
import runpy

joined = runpy.run_path(os.path.join(os.path.dirname(__file__),'joined.py'))
fallback = joined['minimum']
RANK = 4
FIRST = 0
SWITCH = 0
DENSE = 9
CUT = 4
SCORE = 2
LAZY = 0
EQUAL = 1
BEST = 1


def solve(n, rows):
    return minimum(n, [[i for i in range(n) if row >> i & 1] for row in rows])


def minimum(n, points):
    sizes = sorted(map(len,points), reverse=True)
    if not sizes or sizes[0]-sizes[-1] >= 3:
        return fallback(n,points)
    width = sizes[0]
    if width == n:
        return 1
    full = (1 << n)-1
    mark = [0]*n
    tag = 1 << n
    equal = EQUAL and width == sizes[-1]
    if equal:
        for row in points:
            for i in row:
                mark[i] |= tag
            tag <<= 1
        scores = list(map(int.bit_count,mark))
    else:
        scores = [0]*n
        for row in points:
            weight = len(row)+SCORE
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
    caps.extend([n]*(n-lower))
    total = sum(sizes)
    dense = total >= DENSE*n
    floor = sizes[lower-1]-1
    base = [floor*d for d in range(n+1)]
    raw = [None]*(n+1)
    choices = raw.copy()
    masks = raw.copy()
    apart = [0]*(n+1)
    if not equal:
        for row in points:
            extra = len(row)-floor
            if extra == 1:
                for i in row:
                    mark[i] |= tag
                tag <<= 1
            elif extra > 1:
                for j,i in enumerate(row):
                    mark[i] |= tag << (j%extra)
                tag <<= extra
    groups = (tag >> n)-1
    info = [None]*n
    for p,i in enumerate(order,1):
        bit = 1 << (p-1)
        table = raw[p] = {}
        info[i] = p,bit-1,table
        mark[i] |= bit
        apart[p] = bit-1
    for row in points:
        x = 0
        for i in row:
            x |= mark[i]
        inv = full ^ (x & full)
        live = groups ^ (x >> n)
        for i in row:
            p,prefix,table = info[i]
            table[inv & prefix] = live
            apart[p] &= inv

    def build(p):
        table = raw[p]
        seq = sorted(table) if dense else table
        ordered = sorted(seq,key=int.bit_count)
        if LAZY and p >= LAZY:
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

    def search(left,d,live):
        nonlocal witness,closest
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
        if d == 2:
            if live:
                cap = caps[2]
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
            else:
                for a in choices[p]:
                    rest = left & a
                    count = rest.bit_count()
                    if count < closest:
                        closest = count
                        witness = rest,0
                    if count <= limit and (not rest or pair(rest,floor)):
                        return True
        elif live:
            cap = caps[d]
            for a,b in masks[p]:
                rest = left & a
                count = rest.bit_count()
                if count <= cap:
                    child = live & b
                    if count <= limit+child.bit_count() and (not rest or search(rest,d,child)):
                        return True
        else:
            for a in choices[p]:
                rest = left & a
                if rest.bit_count() <= limit and (not rest or search(rest,d,0)):
                    return True
        return False

    starts = []
    witness = None
    expand = n >= 30 and total >= CUT*n
    for d in range(lower,n+1):
        preferred = None
        if starts:
            starts.sort(key=lambda t: t[0])
            if BEST:
                preferred = starts[0][2]
            for _,(tail,live),entry in starts[:16]:
                if search(tail,3,live):
                    return d
            starts.clear()
        elif witness and search(witness[0],3,witness[1]):
            return d
        closest = n+1
        witness = None
        if d == 2:
            if pair(full,width):
                return d
        elif expand and d >= 5:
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
                                pending.append((RANK*size-k,i,rest,child))
            if d*width-n >= SWITCH:
                if FIRST:
                    pending[FIRST:] = sorted(pending[FIRST:])
                else:
                    pending.sort()
            if preferred:
                pending.insert(0,pending.pop(pending.index(preferred)))
            for entry in pending:
                closest = n+1
                witness = None
                if not entry[2] or search(entry[2],d-2,entry[3]):
                    return d
                if witness:
                    starts.append((closest,witness,entry))
        elif search(full,d,groups):
            return d


if __name__ == '__main__':
    main = joined['main']
    main.__globals__['minimum'] = minimum
    main()
    os._exit(0)
