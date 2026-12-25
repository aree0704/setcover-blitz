"""Cumulative controls for revision 2, with additional isolated experiments."""
import os

stage = int(os.getenv('STAGE', '8'))


def solve(n, rows):
    points = [[i for i in range(n) if row >> i & 1] for row in rows]
    return minimum(n, points)


def minimum(n, points, limit=0):
    scores = [0]*n
    sizes = []
    for row in points:
        size = len(row)
        sizes.append(size)
        for i in row:
            scores[i] += size+2 if stage >= 8 else 1000+size
    if not all(scores):
        return -1
    sizes.sort(reverse=True)
    width = sizes[0]
    if width == n:
        return 1
    caps = [0]
    for k in sizes:
        caps.append(caps[-1]+k)
        if caps[-1] >= n:
            break
    lower = len(caps)-1
    caps.extend([n]*(n-lower))
    order = sorted(range(n), key=scores.__getitem__, reverse=True)
    bits = [0]*n
    for p,i in enumerate(order):
        bits[i] = 1 << p
    full = (1 << n)-1
    floor = sizes[lower-1]-1
    if width > sizes[lower-1] and sum(sizes) >= 10*n:
        floor = max(floor-1, 0)
    if stage < 2:
        floor = sizes[min(lower+7,len(sizes)-1)]
    hits = [0]*n
    tag = 1
    rows = []
    for row in points:
        x = sum(map(bits.__getitem__, row))
        rows.append(x)
        excess = len(row)-floor
        if excess == 1:
            for i in row:
                hits[i] |= tag
            tag <<= 1
        elif excess > 1:
            for j,i in enumerate(row):
                hits[i] |= tag << (j % excess)
            tag <<= excess
    live = tag-1
    shift = live.bit_length()
    apart = [(1 << i)-1 for i in range(n+1)]
    raw = [{} for i in range(n+1)]
    by = [[] for i in range(n+1)]
    for x,row in zip(rows, points):
        inv = full ^ x
        if stage >= 4:
            keep = live
            for i in row:
                keep &= ~hits[i]
        for i in row:
            b = bits[i]
            p = b.bit_length()
            apart[p] &= inv
            if stage >= 4:
                raw[p][inv & (b-1)] = keep
            else:
                by[p].append(x)
    cache = [None]*(n+1)
    masks = [None]*(n+1)
    small = [d*floor for d in range(n+1)]
    packing = stage >= 1
    final = stage >= 4

    def build(p):
        table = raw[p]
        if not final:
            prefix = (1 << p)-1
            for x in by[p]:
                row = prefix & x
                mask = live
                while row:
                    i = row.bit_length()-1
                    mask &= ~hits[order[i]]
                    row ^= 1 << i
                table[prefix & ~x] = mask
        choices = []
        for a in sorted(table, key=int.bit_count):
            for b in choices:
                if a & b == b:
                    break
            else:
                choices.append(a)
        cache[p] = choices
        if stage < 3:
            masks[p] = [(a << shift) | table[a] for a in choices]
        else:
            masks[p] = [(a, table[a]) for a in choices]
        return choices

    def plain(left, d, caps):
        p = left.bit_length()
        if packing:
            probe = left & apart[p]
            if d == 2:
                if probe & apart[probe.bit_length()]:
                    return False
            else:
                need = 1
                while probe:
                    need += 1
                    if need > d:
                        return False
                    probe &= apart[probe.bit_length()]
        choices = cache[p] or build(p)
        d -= 1
        cap = caps[d]
        if d == 1:
            for a in choices:
                rest = left & a
                if rest.bit_count() <= cap:
                    if not rest:
                        return True
                    q = rest.bit_length()
                    if packing and rest & apart[q]:
                        continue
                    for b in raw[q] if final else cache[q] or build(q):
                        if not rest & b:
                            return True
        else:
            for a in choices:
                rest = left & a
                if rest.bit_count() <= cap and (not rest or plain(rest,d,caps)):
                    return True
        return False

    def tagged(left, d, alive):
        p = left.bit_length()
        if packing:
            probe = left & apart[p]
            need = 1
            while probe:
                need += 1
                if need > d:
                    return False
                probe &= apart[probe.bit_length()]
        if not cache[p]:
            build(p)
        d -= 1
        cap = caps[d]
        base = small[d]
        if stage < 3:
            state = (left << shift) | alive
            bound = base+shift
            for a in masks[p]:
                child = state & a
                if (child ^ live).bit_count() <= bound:
                    rest = child >> shift
                    if not rest:
                        return True
                    if not child & live:
                        if plain(rest,d,small):
                            return True
                    elif rest.bit_count() <= cap:
                        if d == 2:
                            if plain(rest,d,caps):
                                return True
                        elif tagged(rest,d,child & live):
                            return True
        else:
            for a,b in masks[p]:
                rest = left & a
                count = rest.bit_count()
                if count <= cap:
                    if not rest:
                        return True
                    child = alive & b
                    if count <= base+child.bit_count():
                        if not child:
                            if plain(rest,d,small):
                                return True
                        elif d == 2:
                            if plain(rest,d,caps):
                                return True
                        elif tagged(rest,d,child):
                            return True
        return False

    upper = n
    for d in range(lower,upper+1):
        if d == 2:
            if plain(full,d,caps):
                return d
        elif tagged(full,d,live):
            return d
    return -1


def main():
    source = os.getenv('MAKEFUN_INPUT_DIR','/input')
    dest = os.getenv('MAKEFUN_OUTPUT_DIR','/output')
    name, = os.listdir(source)
    with open(source+'/'+name,'rb') as f:
        data = f.read()
    answers = []
    if stage >= 5:
        lookup = {str(i).encode():i for i in range(65)}
        stream = iter(map(lookup.__getitem__,data.split()))
        for _ in range(next(stream)):
            n = next(stream)
            points = [[next(stream) for i in range(next(stream))] for j in range(next(stream))]
            answers.append(str(minimum(n,points)))
    else:
        lines = iter(data.splitlines())
        for _ in range(int(next(lines))):
            n,m = map(int,next(lines).split())
            points = [list(map(int,next(lines).split()[1:])) for i in range(m)]
            answers.append(str(minimum(n,points)))
    with open(dest+'/'+name[:-3]+'.out','w') as f:
        f.write('\n'.join(answers)+'\n')
    if stage >= 6:
        os._exit(0)


if __name__ == '__main__':
    main()

