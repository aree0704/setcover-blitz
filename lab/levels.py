"""Exact grouped solver with optional full-row counts and priced retries."""
import os

SECOND = 1
FORCE = 1
END = 0
RAW = 1
THRESHOLD = 0
PRICE = 0
LIMIT = 16
TRACE = None
CEILING = 1
DEEP = 6
EXPAND = 4
FLOOR = 2


def solve(n,rows):
    return minimum(n,[[i for i in range(n) if a >> i & 1] for a in rows])


def small(n,points,width):
    full = (1 << n)-1
    choices = [[] for i in range(n)]
    for row in points:
        a = full
        for i in row:
            a ^= 1 << i
        for i in row:
            choices[i].append(a)
    if not all(choices):
        return -1
    cache = {}

    def visit(left,d):
        if cache.get(left,0) >= d:
            return False
        limit = (d-1)*width
        for a in choices[left.bit_length()-1]:
            rest = left & a
            if not rest or rest.bit_count() <= limit and visit(rest,d-1):
                return True
        cache[left] = d
        return False

    for d in range((n+width-1)//width,n+1):
        if visit(full,d):
            return d


def minimum(n,points):
    sizes = list(map(len,points))
    if not sizes:
        return -1
    width = max(sizes)
    if width == n:
        return 1
    if n <= 16 or n <= 24 and len(points) <= 24:
        return small(n,points,width)
    spread = width-min(sizes)
    total = sum(sizes)
    uneven = spread >= 3
    weighted = uneven and width >= 6
    mark = [0]*n
    scores = [0]*n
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
                scores[i] += cost
                by[i].append(j)
    else:
        for row in points:
            cost = len(row)+2
            for i in row:
                scores[i] += cost
    if not all(scores):
        return -1
    order = sorted(range(n),key=scores.__getitem__,reverse=True)
    bits = n
    price = [1]*n
    if weighted:
        ceiling = width+(CEILING if total < 6*n else 2)
        for _ in range(2):
            for i in reversed(order):
                for j in by[i]:
                    if sizes[j] >= ceiling:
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
    floor = max(0,ranked[lower-1]-(FLOOR if uneven else 1))
    base = [d*floor for d in range(n+1)]
    second = SECOND and width > floor+1
    must = [d*(width-1) for d in range(n+1)]
    first = 0
    if spread:
        tag = 1 << bits
        for row,size in zip(points,sizes):
            extra = size-floor
            if second and size == width:
                first |= tag
            if extra == 1:
                for i in row:
                    mark[i] |= tag
                tag <<= 1
            elif extra == 2:
                unit = tag
                both = tag*3
                for i in row:
                    mark[i] |= unit if price[i] == 1 else both
                    if price[i] & 1:
                        unit ^= both
                tag <<= 2
            elif extra > 2:
                u = 0
                for i in row:
                    for _ in range(price[i]):
                        mark[i] |= tag << (u%extra)
                        u += 1
                tag <<= extra
    first >>= bits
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
    force = FORCE == 2 or FORCE and not uneven
    owners = [None]
    for row,size in zip(points,sizes):
        x = 0
        for i in row:
            x |= mark[i]
        inv = full ^ (x & full)
        item = inv,groups ^ (x >> bits)
        if force and size > floor:
            owners.extend([item]*(size-floor))
        for i in row:
            p,table = info[i]
            table.append(item)
            apart[p] &= inv

    def enough(live,need):
        # Align all group positions of a maximum-weight row to its first bit.
        candidates = first & live & (live >> 1)
        for shift in range(2,width-floor):
            candidates &= live >> shift
        return candidates.bit_count() >= need

    cutoff = 16 if not uneven or width >= 13 else bits+1
    dense = total >= 6*n and not uneven

    def build(p):
        if p >= cutoff and (RAW == 1 or RAW == 2 and uneven):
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
        nonlocal witness,closest
        while live:
            a,b = owners[live.bit_length()]
            left &= a
            if not left:
                return True
            live &= b
            d -= 1
            size = left.bit_count()
            if d == 2 and size < closest:
                closest = size
                witness = left,live
            if not d or size > base[d]+live.bit_count():
                return False
        if d == 1:
            for a,_ in raw[left.bit_length()]:
                if not left & a:
                    return True
            return False
        if d == 2:
            return pair(left,floor)
        return search(left,d,0)

    deep = uneven and total < DEEP*n

    def search(left,d,live):
        nonlocal witness,closest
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
                    bound = limit+child.bit_count()
                    if count <= bound:
                        if END and force and child and count == bound:
                            if tight(rest,2,child):
                                return True
                        elif not rest or pair(rest,width if child else floor):
                            return True
        elif live:
            for a,b in options:
                rest = left & a
                count = rest.bit_count()
                if count <= cap:
                    child = live & b
                    bound = limit+child.bit_count()
                    if count <= bound:
                        if second and count > must[d] and not enough(child,count-must[d]):
                            continue
                        if force and child and count == bound:
                            if tight(rest,d,child):
                                return True
                        elif not rest or search(rest,d,child):
                            return True
        else:
            for a,_ in options:
                rest = left & a
                if rest.bit_count() <= limit and (not rest or search(rest,d,0)):
                    return True
        return False

    witness = None
    starts = []
    expand = n >= 30 and total >= EXPAND*n
    for d in range(lower,n+1):
        preferred = None
        closest = bits+1
        if starts:
            starts.sort(key=lambda x:x[0])
            preferred = starts[0][2]
            found = False
            for score,(tail,live),entry in starts[:LIMIT]:
                if TRACE:
                    TRACE(None)
                ok = search(tail,3,live)
                if TRACE:
                    TRACE((d,tail,live,entry,ok))
                if ok:
                    if not TRACE:
                        return d
                    found = True
            if found:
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
            cap = caps[d-2]
            limit = base[d-2]
            for x,live in masks[bits] or build(bits):
                if x.bit_count() <= caps[d-1]:
                    q = x.bit_length()
                    for i,(a,b) in enumerate(masks[q] or build(q)):
                        rest = x & a
                        count = rest.bit_count()
                        if count <= cap:
                            child = live & b
                            k = child.bit_count()
                            if count <= limit+k:
                                pending.append((4*count-k,i,rest,child))
            if uneven or d*width-bits >= THRESHOLD:
                pending.sort()
            if preferred:
                pending.insert(0,pending.pop(pending.index(preferred)))
            for entry in pending:
                closest = bits+1
                witness = None
                if not entry[2] or search(entry[2],d-2,entry[3]):
                    return d
                if witness:
                    score = closest
                    if PRICE:
                        tail,live = witness
                        score = 16*closest-PRICE*live.bit_count()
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
