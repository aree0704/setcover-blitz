"""One grouped search including the dense systems."""
import os

PIVOT_TEST = 1
PRIORITY = 0
ORDER = 1
CUTOFF = 16
CHECK = 0


def solve(n,rows):
    return minimum(n,[[i for i in range(n) if r >> i & 1] for r in rows])


def minimum(n,points):
    sizes = list(map(len,points))
    if not sizes:
        return -1
    width = max(sizes)
    if width == n:
        return 1
    spread = width-min(sizes)
    total = sum(sizes)
    uneven = spread >= 3
    weighted = uneven and width >= 6 and n >= 25
    scores = [0]*n
    mark = [0]*n
    if not spread:
        tag = 1 << n
        for row in points:
            for i in row:
                mark[i] |= tag
            tag <<= 1
        scores = list(map(int.bit_count,mark))
    elif weighted:
        by = [[] for _ in scores]
        for j,row in enumerate(points):
            cost = len(row)+2
            for i in row:
                by[i].append(j)
                scores[i] += cost
    else:
        for row in points:
            cost = len(row)+2
            for i in row:
                scores[i] += cost
    if not all(scores):
        return -1
    order = sorted(range(n),key=scores.__getitem__,reverse=True)
    price = [1]*n
    bits = n
    if weighted:
        limit = width+2
        for _ in range(2):
            for i in reversed(order):
                for j in by[i]:
                    if sizes[j] >= limit:
                        break
                else:
                    price[i] += 1
                    bits += 1
                    for j in by[i]:
                        sizes[j] += 1
    ranked = sorted(sizes,reverse=True)
    width = ranked[0]
    caps = [0]
    for k in ranked:
        caps.append(caps[-1]+k)
        if caps[-1] >= bits:
            break
    lower = len(caps)-1
    caps.extend([bits]*(n-lower))
    floor = max(0,ranked[lower-1]-1-uneven)
    base = [d*floor for d in range(n+1)]
    if spread:
        tag = 1 << bits
        for row,size in zip(points,sizes):
            extra = size-floor
            if extra == 1:
                for i in row:
                    mark[i] |= tag
                tag <<= 1
            elif extra == 2:
                unit = tag
                both = 3*tag
                for i in row:
                    if price[i] == 1:
                        mark[i] |= unit
                        unit ^= both
                    else:
                        mark[i] |= both
                tag <<= 2
            elif extra > 2:
                u = 0
                for i in row:
                    for _ in range(price[i]):
                        mark[i] |= tag << (u%extra)
                        u += 1
                tag <<= extra
    groups = (tag >> bits)-1
    raw = [None]*(bits+1)
    masks = raw.copy()
    apart = [0]*(bits+1)
    info = [None]*n
    p = prefix = 0
    for i in order:
        p += price[i]
        end = (1 << p)-1
        table = raw[p] = []
        info[i] = p,table
        mark[i] |= end ^ prefix
        apart[p] = prefix
        prefix = end
    full = prefix
    force = width == floor+1
    owners = [None]
    for row in points:
        x = 0
        for i in row:
            x |= mark[i]
        inv = full ^ (x & full)
        item = inv,groups ^ (x >> bits)
        if force and len(row) == width:
            owners.append(item)
        for i in row:
            p,table = info[i]
            table.append(item)
            apart[p] &= inv
    if PIVOT_TEST and force:
        through = [0]+[mark[i] >> bits for i in order]

    cutoff = CUTOFF if not uneven or width >= 13 else bits+1
    dense = total >= 6*n and not uneven
    direct = spread or not ORDER

    def build(p):
        if p >= cutoff and direct:
            masks[p] = raw[p]
        else:
            prefix = (1 << p)-1
            table = {a & prefix:b for a,b in raw[p]}
            seq = sorted(table) if dense else table
            ordered = sorted(seq,key=int.bit_count)
            if p < cutoff:
                keep = []
                for a in ordered:
                    for b in keep:
                        if a & b == b:
                            break
                    else:
                        keep.append(a)
                ordered = keep
            masks[p] = [(a,table[a]) for a in ordered]
        return masks[p]

    def pair(left,cap):
        p = left.bit_length()
        probe = left & apart[p]
        if probe & apart[probe.bit_length()]:
            return False
        for a,_ in raw[p]:
            rest = left & a
            if rest.bit_count() <= cap:
                q = rest.bit_length()
                if not rest & apart[q]:
                    if not rest:
                        return True
                    for b,_ in raw[q]:
                        if not rest & b:
                            return True
        return False

    def tight(left,d,live):
        nonlocal closest,witness
        while live:
            a,b = owners[live.bit_length()]
            left &= a
            live &= b
            d -= 1
            count = left.bit_count()
            if d == 2:
                if count < closest:
                    closest = count
                    witness = left,live
                return count <= base[2]+live.bit_count() and (not left or pair(left,width if live else floor))
            if count > base[d]+live.bit_count():
                return False
        return not left or search(left,d,0)

    deep = uneven and total < 6*n

    def search(left,d,live):
        nonlocal closest,witness
        p = left.bit_length()
        if d == 3 or deep:
            probe = left & apart[p]
            probe &= apart[probe.bit_length()]
            need = 2
            while probe:
                need += 1
                if need > d:
                    return False
                probe &= apart[probe.bit_length()]
        options = masks[p] or build(p)
        d -= 1
        limit = base[d]
        cap = caps[d]
        if d == 2:
            for a,b in options:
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
            for a,b in options:
                rest = left & a
                count = rest.bit_count()
                if count <= cap:
                    child = live & b
                    if count <= (bound := limit+child.bit_count()):
                        if force and count == bound and child:
                            if tight(rest,d,child):
                                return True
                        elif force and PIVOT_TEST and count == cap and d > CHECK:
                            if child & through[rest.bit_length()] and search(rest,d,child):
                                return True
                        elif not rest or search(rest,d,child):
                            return True
        else:
            for a,_ in options:
                rest = left & a
                if rest.bit_count() <= limit and (not rest or search(rest,d,0)):
                    return True
        return False

    starts = []
    witness = None
    expand = n >= 30 and total >= 4*n
    threshold = 0 if uneven else (9 if spread else 6)
    for d in range(lower,n+1):
        preferred = None
        if starts:
            starts.sort(key=lambda t:t[0])
            preferred = starts[0][2]
            for _,(tail,live),entry in starts[:16]:
                if search(tail,3,live):
                    return d
            starts.clear()
        elif witness and search(witness[0],3,witness[1]):
            return d
        closest = bits+1
        witness = None
        if d == 2:
            if pair(full,width):
                return d
        elif expand and d >= 5:
            pending = []
            limit = base[d-2]
            cap = caps[d-2]
            for x,live in masks[bits] or build(bits):
                if x.bit_count() <= caps[d-1]:
                    q = x.bit_length()
                    for i,(a,b) in enumerate(masks[q] or build(q)):
                        rest = x & a
                        size = rest.bit_count()
                        if size <= cap:
                            child = live & b
                            k = child.bit_count()
                            if size <= limit+k:
                                pending.append((4*size-k,i,rest,child))
            if d*width-bits >= threshold:
                pending.sort()
            if preferred:
                pending.insert(0,pending.pop(pending.index(preferred)))
            for entry in pending:
                closest = bits+1
                witness = None
                if not entry[2] or search(entry[2],d-2,entry[3]):
                    return d
                if witness:
                    score = 16*closest-17*witness[1].bit_count() if PRIORITY else closest
                    starts.append((score,witness,entry))
        elif search(full,d,groups):
            return d


def main():
    import gc
    gc.disable()
    source = os.getenv('MAKEFUN_INPUT_DIR','/input')
    dest = os.getenv('MAKEFUN_OUTPUT_DIR','/output')
    name, = os.listdir(source)
    lookup = {str(i).encode():i for i in range(65)}
    with open(source+'/'+name,'rb') as f:
        data = list(map(lookup.__getitem__,f.read().split()))
    out = []
    pos = 1
    for _ in range(data[0]):
        n,m = data[pos],data[pos+1]
        pos += 2
        rows = []
        for _ in range(m):
            end = pos+data[pos]+1
            rows.append(data[pos+1:end])
            pos = end
        out.append(str(minimum(n,rows)))
    with open(dest+'/'+name[:-3]+'.out','w') as f:
        f.write('\n'.join(out)+'\n')


if __name__ == '__main__':
    main()
    os._exit(0)
