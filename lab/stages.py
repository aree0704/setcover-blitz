"""Exact cover size with optional experiments on the grouped bound."""
import os

WEIGHTS = 1
FORCE = 1
RANK = 4
FUSE = 1
DEEP = 0
DROP = 0
TRIAL = 0
TRACE = None


def solve(n, rows):
    return minimum(n, [[i for i in range(n) if row >> i & 1] for row in rows])


def minimum(n, points):
    scores = [0]*n
    lengths = []
    for row in points:
        cost = len(row)+2
        lengths.append(cost-2)
        for i in row:
            scores[i] += cost
    if not all(scores):
        return -1
    width = max(lengths)
    if width == n:
        return 1
    order = sorted(range(n), key=scores.__getitem__, reverse=True)
    spread = width-min(lengths)
    total = sum(lengths)
    dense = total >= 9*n
    bits = n
    price = [1]*n
    weighted = WEIGHTS == 2 or WEIGHTS and width >= 6 and (spread >= 5 or spread >= 3 and total <= 9*n)
    if weighted:
        through = [[] for i in order]
        for j,row in enumerate(points):
            for i in row:
                through[i].append(j)
        for _ in range(2):
            for i in reversed(order):
                for j in through[i]:
                    if lengths[j] > width:
                        break
                else:
                    price[i] += 1
                    bits += 1
                    for j in through[i]:
                        lengths[j] += 1
    sizes = sorted(lengths, reverse=True)
    width = sizes[0]
    caps = [0]
    for size in sizes:
        caps.append(caps[-1]+size)
        if caps[-1] >= bits:
            break
    lower = len(caps)-1
    caps.extend([bits]*(n-lower))
    floor = max(0,sizes[lower-1]-1-(dense and spread >= 3)-DROP)
    base = [floor*d for d in range(n+1)]
    info = [None]*n
    raw = [None]*(bits+1)
    apart = [0]*(bits+1)
    prefix = p = 0
    for i in order:
        p += price[i]
        end = (1 << p)-1
        raw[p] = {}
        apart[p] = prefix
        info[i] = p, prefix, raw[p], end ^ prefix
        prefix = end
    full = prefix
    marks = [0]*n
    owner = [None]
    tag = 1
    for row,size in zip(points,lengths):
        extra = size-floor
        if extra <= 0:
            continue
        owner.extend([None]*extra)
        if extra == 1:
            for i in row:
                marks[i] |= tag
        elif extra == 2:
            toggle = tag
            for i in row:
                if price[i] > 1:
                    marks[i] |= 3*tag
                else:
                    marks[i] |= toggle
                    toggle ^= 3*tag
        else:
            u = 0
            for i in row:
                for _ in range(price[i]):
                    marks[i] |= tag << (u % extra)
                    u += 1
        tag <<= extra
    groups = tag-1
    if FUSE:
        for i,(p,prefix,table,block) in enumerate(info):
            info[i] = p,prefix,table,block | (marks[i] << bits)
    index = 1
    for row,size in zip(points,lengths):
        x = 0
        if FUSE:
            for i in row:
                x |= info[i][3]
            inv = full ^ (x & full)
            live = groups ^ (x >> bits)
        else:
            killed = 0
            for i in row:
                x |= info[i][3]
                killed |= marks[i]
            inv = full ^ x
            live = groups ^ killed
        if size > floor:
            if FORCE:
                owner[index:index+size-floor] = [(inv,live)]*(size-floor)
            index += size-floor
        for i in row:
            p,prefix,table,_ = info[i]
            table[inv & prefix] = live
            apart[p] &= inv

    masks = [None]*(bits+1)
    choices = masks.copy()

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

    def search(left,d,live):
        nonlocal witness, closest
        if FORCE and live:
            while live and left.bit_count() == base[d]+live.bit_count():
                a,b = owner[live.bit_length()]
                left &= a
                if not left:
                    return True
                live &= b
                d -= 1
                if d == 0 or left.bit_count() > base[d]+live.bit_count():
                    return False
            if d == 1:
                for a in raw[left.bit_length()]:
                    if not left & a:
                        return True
                return False
            if d == 2:
                return pair(left,width if live else floor)
        p = left.bit_length()
        if d == 3 or DEEP and spread >= 3:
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
            cap = caps[2]
            for a,b in masks[p]:
                rest = left & a
                count = rest.bit_count()
                if count < closest:
                    closest = count
                    witness = rest,live & b
                if count <= cap:
                    child = live & b
                    if count <= limit + child.bit_count():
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
    expand = n >= 30 and total >= 6*n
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
                                score = RANK*size-k if RANK else size
                                pending.append((score,i,rest,child))
            if RANK or dense and d*width-bits >= 5:
                pending.sort()
            if preferred:
                pending.insert(0,pending.pop(pending.index(preferred)))
            found = False
            for entry in pending:
                closest = bits+1
                witness = None
                if TRACE:
                    TRACE(None)
                ok = not entry[2] or search(entry[2],d-2,entry[3])
                if TRACE:
                    TRACE((d,entry,ok))
                if ok:
                    if not TRACE:
                        return d
                    found = True
                if witness:
                    starts.append((closest,witness,entry))
            if found:
                return d
        elif search(full,d,groups):
            return d


def main():
    import gc
    gc.disable()
    folder = os.getenv('MAKEFUN_INPUT_DIR','/input')
    dest = os.getenv('MAKEFUN_OUTPUT_DIR','/output')
    name, = os.listdir(folder)
    lookup = {str(i).encode():i for i in range(65)}
    with open(folder+'/'+name,'rb') as f:
        data = list(map(lookup.__getitem__, f.read().split()))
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
