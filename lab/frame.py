"""Exact search with one point and group representation."""
import os

WEIGHT = 1
FORCE = 2
RAW = 1
SORT = 1
TINY = 1
CUT = 16
FLOOR = 2
DEEP = 6
EXPAND = 4
RETRIES = 16
TRACE = None


def solve(n, rows):
    return minimum(n, [[i for i in range(n) if r >> i & 1] for r in rows])


def small(n,points,width):
    through = [[] for _ in range(n)]
    full = (1 << n)-1
    for row in points:
        a = full
        for i in row:
            a ^= 1 << i
        for i in row:
            through[i].append(a)
    if not all(through):
        return -1
    failed = {}

    def visit(left,d):
        if failed.get(left,0) >= d:
            return False
        limit = (d-1)*width
        for a in through[left.bit_length()-1]:
            rest = left & a
            if not rest or rest.bit_count() <= limit and visit(rest,d-1):
                return True
        failed[left] = d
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
    if TINY and (n <= 16 or n <= 24 and len(points) <= 24):
        return small(n,points,width)
    spread = width-min(sizes)
    total = sum(sizes)
    uneven = spread >= 3
    weighted = WEIGHT and uneven and width >= 6
    if WEIGHT == 2:
        weighted = weighted and n >= 25 and total < 9*n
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
        incident = [[] for _ in scores]
        for j,row in enumerate(points):
            cost = len(row)+2
            for i in row:
                incident[i].append(j)
                scores[i] += cost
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
        ceiling = width+1+(total >= 6*n or WEIGHT == 2)
        for _ in range(2):
            for i in reversed(order):
                for j in incident[i]:
                    if sizes[j] >= ceiling:
                        break
                else:
                    price[i] += 1
                    bits += 1
                    for j in incident[i]:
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
    base = [floor*d for d in range(n+1)]

    if spread:
        tag = 1 << bits
        for row,size in zip(points,sizes):
            extra = size-floor
            if extra == 1:
                for i in row:
                    mark[i] |= tag
                tag <<= 1
            elif extra == 2:
                both = 3*tag
                unit = tag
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
    groups = (tag >> bits)-1
    full = (1 << bits)-1
    raw = [None]*(bits+1)
    masks = raw.copy()
    choices = raw.copy()
    apart = [0]*(bits+1)
    info = [None]*n
    prefix = p = 0
    for i in order:
        p += price[i]
        end = (1 << p)-1
        table = raw[p] = []
        info[i] = p,table
        mark[i] |= end ^ prefix
        apart[p] = prefix
        prefix = end
    owners = [None]
    for row,size in zip(points,sizes):
        x = 0
        for i in row:
            x |= mark[i]
        inv = full ^ (x & full)
        pairmask = inv,groups ^ (x >> bits)
        if FORCE and size > floor:
            owners.extend([pairmask]*(size-floor))
        for i in row:
            p,table = info[i]
            table.append(pairmask)
            apart[p] &= inv

    dense = not uneven and total >= 6*n
    cutoff = CUT if not uneven or width >= 13 else bits+1

    def build(p):
        if RAW and p >= cutoff:
            masks[p] = raw[p]
            choices[p] = [a for a,b in raw[p]]
        else:
            prefix = (1 << p)-1
            table = {a & prefix:b for a,b in raw[p]}
            seq = sorted(table) if dense else table
            ordered = sorted(seq,key=int.bit_count)
            if p >= cutoff:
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
        test = left & apart[p]
        if test & apart[test.bit_length()]:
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

    deep = uneven and total < DEEP*n

    def search(left,d,live):
        nonlocal witness,closest
        if FORCE and live:
            while live and left.bit_count() == base[d]+live.bit_count():
                a,b = owners[live.bit_length()]
                left &= a
                live &= b
                d -= 1
                count = left.bit_count()
                if not count:
                    return True
                if FORCE == 2 and d == 2 and count < closest:
                    closest = count
                    witness = left,live
                if not d or count > base[d]+live.bit_count():
                    return False
            if d == 1:
                for a,_ in raw[left.bit_length()]:
                    if not left & a:
                        return True
                return False
            if d == 2:
                return pair(left,width if live else floor)
        p = left.bit_length()
        if d == 3 or deep:
            test = left & apart[p]
            test &= apart[test.bit_length()]
            need = 2
            while test:
                need += 1
                if need > d:
                    return False
                test &= apart[test.bit_length()]
        if not masks[p]:
            build(p)
        d -= 1
        limit = base[d]
        if d == 2:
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
    expand = n >= 30 and total >= EXPAND*n
    threshold = 0 if SORT or uneven else (9 if spread else 6)
    for d in range(lower,n+1):
        preferred = None
        closest = bits+1
        if starts:
            starts.sort(key=lambda t:t[0])
            preferred = starts[0][2]
            solved = False
            for count,(tail,live),entry in starts[:RETRIES]:
                if TRACE:
                    TRACE(None)
                ok = search(tail,3,live)
                if TRACE:
                    TRACE((d,count,tail,live,entry,ok))
                if ok:
                    if not TRACE:
                        return d
                    solved = True
            if solved:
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
                    starts.append((closest,witness,entry))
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
