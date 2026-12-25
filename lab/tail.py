"""Final two rows via incidence chunks, pair unions, memoization or a size test."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core

mode = int(os.getenv('TAIL', '4'))


def experiment(n, rows, incident, capacity, lower, ranked):
    full = (1 << n)-1
    cache = [None]*(n+1)
    maximum = [0]*(n+1)
    pairs = [None]*(n+1)
    memo = {}
    if mode == 1:
        anyrow = (1 << len(rows))-1
        columns = [sum(1 << j for j in js) for js in incident]
        chunks = []
        for offset in range(0, n, 6):
            masks = [anyrow]
            for col in columns[offset:offset+6]:
                masks += [x & col for x in masks]
            chunks.append(masks)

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
        maximum[p] = p-options[0].bit_count()
        return options

    def last(left, d):
        p = left.bit_length()
        options = cache[p] or build(p)
        for keep in options:
            if not left & keep:
                return True
        return False

    def visit(left, d):
        p = left.bit_length()
        options = cache[p] or build(p)
        if d <= 1:
            return last(left, d)
        if d == 2:
            if mode == 2:
                if pairs[p] is None:
                    pairs[p] = {a & ~b for a in options for b in rows}
                for both in pairs[p]:
                    if not left & both:
                        return True
                return False
            cap = capacity[1]
            for keep in options:
                rest = left & keep
                count = rest.bit_count()
                if count > cap:
                    continue
                if not rest:
                    return True
                if mode == 1:
                    possible = chunks[0][rest & 63]
                    k = 1
                    rest >>= 6
                    while possible and rest:
                        possible &= chunks[k][rest & 63]
                        rest >>= 6
                        k += 1
                    if possible:
                        return True
                elif mode == 3:
                    result = memo.get(rest)
                    if result is None:
                        result = memo[rest] = last(rest, 1)
                    if result:
                        return True
                else:
                    q = rest.bit_length()
                    choices = cache[q] or build(q)
                    if count <= maximum[q]:
                        for mask in choices:
                            if not rest & mask:
                                return True
            return False
        d -= 1
        cap = capacity[d]
        if d == 2 and left.bit_count() > maximum[p]+cap:
            return False
        for keep in options:
            child = left & keep
            if child.bit_count() <= cap and (not child or visit(child, d)):
                return True
        return False

    for d in range(lower, n+1):
        if visit(full, d):
            return d


solve = core.install(experiment)
if __name__ == '__main__':
    core.main()
