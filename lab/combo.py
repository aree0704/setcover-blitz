"""Evaluate combined strategies with real file parsing and process costs."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core

offset = int(os.getenv('OFFSET', '2'))
heuristic = int(os.getenv('HEURISTIC', '0'))
switch = int(os.getenv('SWITCH', '2'))


def experiment(n, rows, incident, capacity, lower, ranked):
    full = (1 << n)-1
    k = ranked[0]
    if lower == 1:
        return 1
    cache = [None]*(n+1)
    maxima = [0]*(n+1)
    base = ranked[min(len(rows)-1, max(0,lower+offset))]
    use_tags = base < k and lower >= 3
    if use_tags:
        hits = [0]*n
        tag = 1
        for row in rows:
            excess = row.bit_count()-base
            if excess > 0:
                group = [tag << i for i in range(excess)]
                tag <<= excess
                i = 0
                while row:
                    p = row.bit_length()-1
                    hits[p] |= group[i % excess]
                    row ^= 1 << p
                    i += 1
        tags = tag-1
        shift = tags.bit_length()
        masks = [None]*(n+1)
        smallcap = [base*d for d in range(n+1)]
    exact = None
    if k == ranked[lower-1]:
        exact = [[] for i in range(n+1)]
        for x in rows:
            if x.bit_count() == k:
                exact[x.bit_length()].append(x)
        fullrows = set(rows)

    def build(p):
        prefix = (1 << p)-1
        options = []
        for row in sorted({rows[j] & prefix for j in incident[p-1]}, key=int.bit_count, reverse=True):
            for keep in options:
                if not row & keep:
                    break
            else:
                options.append(prefix ^ row)
        cache[p] = options
        maxima[p] = p-options[0].bit_count()
        return options

    def mark(p):
        prefix = (1 << p)-1
        out = []
        for keep in cache[p] or build(p):
            x = prefix ^ keep
            killed = 0
            while x:
                i = x.bit_length()-1
                killed |= hits[i]
                x ^= 1 << i
            out.append((keep << shift) | (tags ^ killed))
        masks[p] = out
        return out

    def tight(left, d):
        if d == 1:
            return left in fullrows
        for x in exact[left.bit_length()]:
            if x & left == x and tight(left ^ x, d-1):
                return True
        return False

    def visit(left, d, caps):
        p = left.bit_length()
        options = cache[p] or build(p)
        d -= 1
        cap = caps[d]
        if d == 1:
            for keep in options:
                child = left & keep
                size = child.bit_count()
                if size <= cap:
                    if not child:
                        return True
                    q = child.bit_length()
                    last = cache[q] or build(q)
                    if size <= maxima[q]:
                        for mask in last:
                            if not child & mask:
                                return True
        elif exact and cap == k*d:
            for keep in options:
                child = left & keep
                size = child.bit_count()
                if size < cap:
                    if not child or visit(child, d, caps):
                        return True
                elif size == cap and tight(child, d):
                    return True
        else:
            for keep in options:
                child = left & keep
                if child.bit_count() <= cap and (not child or visit(child, d, caps)):
                    return True
        return False

    def tagged(state, d):
        p = state.bit_length()-shift
        d -= 1
        cap = capacity[d]
        limit = d*base+shift
        for mask in masks[p] or mark(p):
            child = state & mask
            if (child ^ tags).bit_count() <= limit:
                rest = child >> shift
                if not rest:
                    return True
                if not child & tags:
                    if visit(rest, d, smallcap):
                        return True
                elif rest.bit_count() <= cap:
                    if d <= switch:
                        if visit(rest, d, capacity):
                            return True
                    elif tagged(child, d):
                        return True
        return False

    upper = n
    if heuristic and (heuristic == 1 or use_tags):
        left = full
        picked = []
        while left:
            best = 0
            for r in rows:
                gain = (r & left).bit_count()
                if gain > best:
                    best, winner = gain, r
            picked.append(winner)
            left &= ~winner
        upper = len(picked)
        if upper > lower:
            for i in range(upper-2):
                rest = full
                for j, r in enumerate(picked[:-2]):
                    if i != j:
                        rest &= ~r
                if not rest or visit(rest, 2, capacity):
                    upper -= 1
                    break
    for d in range(lower, upper):
        if use_tags and d > switch:
            if tagged((full << shift) | tags, d):
                return d
        elif visit(full, d, capacity):
            return d
    return upper


solve = core.install(experiment)
if __name__ == '__main__':
    core.main()
