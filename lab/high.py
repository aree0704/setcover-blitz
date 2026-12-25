"""Extra work at the root and first levels only."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core

mode = int(os.getenv('HIGH', '1'))


def experiment(n, rows, incident, capacity, lower, ranked):
    full = (1 << n)-1
    cache = [None]*(n+1)
    neighbors = []
    if mode in (1, 2):
        for js in incident:
            union = 0
            for j in js:
                union |= rows[j]
            neighbors.append(full ^ union)

    def possible(left, d):
        if mode in (1, 2):
            pool = left
            while pool:
                pool &= neighbors[pool.bit_length()-1]
                d -= 1
                if not d:
                    return not pool
            return True
        if mode == 3:
            gains = [(x & left).bit_count() for x in rows]
            total = 0
            while left:
                i = left.bit_length()-1
                total += 1000 // max(map(gains.__getitem__, incident[i]))
                left ^= 1 << i
            return total <= 1000*d
        gains = sorted(((x & left).bit_count() for x in rows), reverse=True)
        return sum(gains[:d]) >= left.bit_count()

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
        return options

    def visit(left, d):
        if d >= stop and not possible(left, d):
            return False
        p = left.bit_length()
        options = cache[p] or build(p)
        if d == 1:
            for keep in options:
                if not left & keep:
                    return True
        else:
            d -= 1
            cap = capacity[d]
            for keep in options:
                child = left & keep
                if child.bit_count() <= cap and (not child or visit(child, d)):
                    return True
        return False

    for d in range(lower, n+1):
        stop = d-1 if mode == 1 else d-2
        if visit(full, d):
            return d


solve = core.install(experiment)
if __name__ == '__main__':
    core.main()
