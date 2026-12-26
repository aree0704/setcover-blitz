"""Search with tests for tight and almost tight row capacities."""
import os

FORCE = 1
CONFLICT = 0
ONE = 0
COST = 0
OFFSET = 1
EXPAND = 6
DEPTH = 3
REPLAY = 16
CEILING = 1
PIVOT = 2
TIES = 1
APART = 6


def solve(n, rows):
    return minimum(n, [[i for i in range(n) if row >> i & 1] for row in rows])


def minimum(n, points):
    scores = [0]*n
    for row in points:
        weight = len(row)+PIVOT
        for i in row:
            scores[i] += weight
    if not all(scores):
        return -1
    sizes = list(map(len,points))
    width = max(sizes)
    if width == n:
        return 1
    order = sorted(range(n), key=scores.__getitem__, reverse=True)
    total = sum(sizes)
    dense = total >= 9*n
    spread = width-min(sizes)
    bits = n
    price = [1]*n
    weighted = width >= 6 and (spread >= 5 or spread >= 3 and total <= 9*n)
    if weighted:
        by = [[] for _ in order]
        for j,row in enumerate(points):
            for i in row:
                by[i].append(j)
        limit = width+CEILING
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
    floor = max(0,ranked[lower-1]-OFFSET-(dense and spread >= 3))
    base = [floor*d for d in range(n+1)]
    raw = [None]*(bits+1)
    apart = [0]*(bits+1)
    info = [None]*n
    masks = raw.copy()
    choices = raw.copy()
    full = (1 << bits)-1
    hit = [0]*n
    tag = 1 << bits
    for row,size in zip(points,sizes):
        excess = size-floor
        if excess > 0:
            if excess == 1:
                for i in row:
                    hit[i] |= tag
            elif excess == 2:
                unit = tag
                for i in row:
                    if price[i] == 1:
                        hit[i] |= unit
                        unit ^= tag*3
                    else:
                        hit[i] |= tag*3
            else:
                u = 0
                for i in row:
                    for _ in range(price[i]):
                        hit[i] |= tag << (u % excess)
                        u += 1
            tag <<= excess
    groups = (tag >> bits)-1
    prefix = p = 0
    for i in order:
        p += price[i]
        end = (1 << p)-1
        table = raw[p] = {}
        info[i] = p,prefix,table
        hit[i] |= end ^ prefix
        apart[p] = prefix
        prefix = end
    owners = [None]
    for row,size in zip(points,sizes):
        x = 0
        for i in row:
            x |= hit[i]
        inv = full ^ (x & full)
        live = groups ^ (x >> bits)
        if FORCE and size > floor:
            j = len(owners)-1
            own = ((1 << (size-floor))-1) << j
            owners.extend([(inv,live,groups ^ own)]*(size-floor))
        for i in row:
            p,prefix,table = info[i]
            table[inv & prefix] = live
            apart[p] &= inv

    def build(p):
        table = raw[p]
        seq = sorted(table) if dense else table
        ordered = sorted(seq,key=int.bit_count)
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

    def conflict(left, live):
        # Greedy matching of pairs sharing a still uncovered point.
        budget = 1
        while live:
            a,_,other = owners[live.bit_length()]
            live &= other
            tail = live
            common = left ^ (left & a)
            while tail:
                b,_,second = owners[tail.bit_length()]
                if common & b != common:
                    if not budget:
                        return True
                    budget -= 1
                    live &= second
                    break
                tail &= second
        return False

    def tight(left,d,live,slack):
        while live:
            a,b,other = owners[live.bit_length()]
            if slack and (live & other).bit_count()+1 == live.bit_count():
                if tight(left,d,live & other,0):
                    return True
            left &= a
            if not left:
                return True
            d -= 1
            live &= b
            slack = base[d]+live.bit_count()-left.bit_count()
            if d == 0 or slack < 0:
                return False
        if d == 1:
            for a in raw[left.bit_length()]:
                if not left & a:
                    return True
            return False
        if d == 2:
            return pair(left,floor)
        return search(left,d,0)

    deep = total < APART*n and spread >= 3

    def search(left,d,live):
        nonlocal witness,closest
        if FORCE and live and d >= DEPTH:
            slack = base[d]+live.bit_count()-left.bit_count()
            if slack < 0:
                return False
            if slack == 1 and CONFLICT and live.bit_count() >= 4 and conflict(left,live):
                return False
            if slack <= ONE:
                return tight(left,d,live,slack)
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

    witness = None
    starts = []
    expand = n >= 30 and total >= EXPAND*n
    for d in range(lower,n+1):
        preferred = None
        if starts:
            starts.sort(key=lambda t: t[0])
            preferred = starts[0][2]
            for _,(tail,live),entry in starts[:REPLAY]:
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
            for x,live in masks[bits] or build(bits):
                if x.bit_count() <= caps[d-1]:
                    q = x.bit_length()
                    for i,(a,b) in enumerate(masks[q] or build(q)):
                        rest = x & a
                        size = rest.bit_count()
                        if size <= caps[d-2]:
                            child = live & b
                            k = child.bit_count()
                            if size <= base[d-2]+k:
                                score = 24*size-8*k+rest.bit_length() if COST else 4*size-k
                                pending.append((score,i*TIES,rest,child))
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
