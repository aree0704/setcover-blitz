"""Exact minimum cover with weighted and packed capacity tests."""
import os

PACK = 9
FORCE = 1
UNSORTED = 1
PIVOT = 2
FIRST = 6
NEAR = 9
EXTRA = 2
RETRY = 0
SHORT = 1


def solve(n,rows):
    return minimum(n,[[i for i in range(n) if a >> i & 1] for a in rows])


def tiny(n,points,width):
    full = (1 << n)-1
    rows = [[] for _ in range(n)]
    for row in points:
        a = full
        for i in row:
            a ^= 1 << i
        for i in row:
            rows[i].append(a)
    if not all(rows):
        return -1
    failed = {}

    def visit(left,d):
        if failed.get(left,0) >= d:
            return False
        cap = (d-1)*width
        for a in rows[left.bit_length()-1]:
            rest = left & a
            if not rest or rest.bit_count() <= cap and visit(rest,d-1):
                return True
        failed[left] = d
        return False

    for d in range((n+width-1)//width,n+1):
        if visit(full,d):
            return d


def gain_cover(n,points,order,width,lower):
    stride = width.bit_length()+1
    guard = 1 << (stride-1)
    length = stride*len(points)
    unit = ((1 << length)-1)//(2*guard-1)
    flags = unit*guard
    bias = [unit*(guard-k) for k in range(width+1)]
    full = (1 << n)-1
    bits = [0]*n
    for p,i in enumerate(order):
        bits[i] = 1 << p
    ranked = []
    for row in points:
        mask = 0
        for i in row:
            mask |= bits[i]
        ranked.append((len(row),mask,row))
    inc = [0]*(n+1)
    remove = [0]*(length+1)
    keep = remove.copy()
    tails = [[] for _ in inc]
    bit = 1
    for _,mask,row in sorted(ranked):
        inv = full ^ mask
        j = bit.bit_length()+stride-1
        remove[j] = inv
        keep[j] = flags ^ (guard*bit)
        for i in row:
            p = bits[i].bit_length()
            inc[p] |= bit
            tails[p].append(inv)
        bit <<= stride
    through = [x*guard for x in inc]
    losses = {}

    def search(left,size,d,gain,allowed,top):
        slack = d*top-size
        level = top
        marks = (gain+bias[level]) & allowed
        while (count := marks.bit_count()) < d:
            slack -= d-count
            if slack < 0:
                return False
            level -= 1
            if not count:
                top = level
            if not level:
                break
            marks = (gain+bias[level]) & allowed
        if level-slack > 1:
            allowed = marks if not slack else (gain+bias[level-slack]) & allowed
        options = through[left.bit_length()] & allowed
        big = (gain+bias[(size+d-1)//d]) & allowed
        if big.bit_count() < options.bit_count():
            options = big
        d -= 1
        while options:
            j = options.bit_length()
            options &= keep[j]
            allowed &= keep[j]
            rest = left & remove[j]
            if not rest:
                return True
            x = left ^ rest
            loss = losses.get(x)
            if loss is None:
                y = x
                loss = 0
                while y:
                    p = y.bit_length()
                    loss += inc[p]
                    y ^= 1 << (p-1)
                losses[x] = loss
            child = gain-loss
            count = rest.bit_count()
            if d == 2:
                big = (child+bias[(count+1)>>1]) & allowed
                while big:
                    t = big.bit_length()
                    tail = rest & remove[t]
                    if not tail:
                        return True
                    for inv in tails[tail.bit_length()]:
                        if not inv & tail:
                            return True
                    big &= keep[t]
            elif search(rest,count,d,child,allowed,top):
                return True
        return False

    root = sum(inc)
    for d in range(lower,n+1):
        if search(full,n,d,root,flags,width):
            return d


def minimum(n,points):
    sizes = list(map(len,points))
    if not sizes:
        return -1
    width = max(sizes)
    if width == n:
        return 1
    if SHORT and (n <= 16 or n <= 24 and len(points) <= 24):
        return tiny(n,points,width)
    spread = width-min(sizes)
    total = sum(sizes)
    uneven = spread >= 3
    packed = uneven and total >= PACK*n
    weighted = uneven and not packed and width >= 6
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
            cost = len(row)+PIVOT
            for i in row:
                scores[i] += cost
                by[i].append(j)
    else:
        for row in points:
            cost = len(row)+PIVOT
            for i in row:
                scores[i] += cost
    if not all(scores):
        return -1
    order = sorted(range(n),key=scores.__getitem__,reverse=True)
    bits = n
    price = [1]*n
    if weighted:
        limit = width+EXTRA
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
    if packed and lower >= 3:
        return gain_cover(n,points,order,width,lower)
    caps.extend([bits]*(n-lower))
    floor = max(0,ranked[lower-1]-1-uneven)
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
    prefix = p = 0
    for i in order:
        p += price[i]
        end = (1 << p)-1
        table = raw[p] = {}
        info[i] = p,prefix,table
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
        live = groups ^ (x >> bits)
        if force and size > floor:
            if size == floor+1:
                owners.append((inv,live))
            else:
                owners.extend([(inv,live)]*(size-floor))
        for i in row:
            p,prefix,table = info[i]
            table[inv & prefix] = live
            apart[p] &= inv

    cutoff = 16 if not uneven or width >= 13 else bits+1
    direct = UNSORTED == 2 or UNSORTED and spread
    dense = not uneven and total >= 6*n

    def build(p):
        table = raw[p]
        if p >= cutoff and direct:
            masks[p] = list(table.items())
        else:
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
        for a in raw[p]:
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
        nonlocal witness,closest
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
            if not left:
                return True
        return search(left,d,0)

    deep = uneven and total < 6*n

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
        if d == 2:
            cap = caps[2]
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
            cap = caps[d]
            for a,b in options:
                rest = left & a
                count = rest.bit_count()
                if count <= cap:
                    child = live & b
                    bound = limit+child.bit_count()
                    if count <= bound:
                        if force and count == bound and child:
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

    starts = []
    witness = None
    expand = n >= 30 and total >= 4*n
    threshold = 0 if uneven else (NEAR if spread else FIRST)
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
                    score = 16*closest-17*witness[1].bit_count() if RETRY else closest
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
