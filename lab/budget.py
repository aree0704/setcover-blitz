"""Specialize equal and nearly equal lengths by remaining overlap budget."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core
import combo

threshold = int(os.getenv('BUDGET', '1'))


def experiment(n, rows, incident, capacity, lower, ranked):
    if lower < 2 or ranked[0] != ranked[lower-1]:
        return combo.experiment(n, rows, incident, capacity, lower, ranked)
    full = (1 << n)-1
    k = ranked[0]
    exact = [[] for i in range(n+1)]
    whole = set(rows)
    for x in rows:
        if x.bit_count() == k:
            exact[x.bit_length()].append(x)
    cache = [None]*(n+1)
    near = [None]*(n+1)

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
        near[p] = [a for a in options if a.bit_count() <= p-k+1]
        return options

    def tight(left, d):
        if d == 1:
            return left in whole
        for x in exact[left.bit_length()]:
            if x & left == x and tight(left ^ x, d-1):
                return True
        return False

    def visit(left, d, slack):
        p = left.bit_length()
        options = cache[p] or build(p)
        if slack == 1 and threshold:
            options = near[p]
        d -= 1
        cap = k*d
        if d == 1:
            for keep in options:
                rest = left & keep
                size = rest.bit_count()
                if size < k:
                    if not rest:
                        return True
                    q = rest.bit_length()
                    last = cache[q] or build(q)
                    if size == k-1:
                        last = near[q]
                    for mask in last:
                        if not rest & mask:
                            return True
                elif size == k and rest in whole:
                    return True
        else:
            for keep in options:
                rest = left & keep
                size = rest.bit_count()
                if size < cap:
                    if not rest or visit(rest, d, cap-size):
                        return True
                elif size == cap and tight(rest, d):
                    return True
        return False

    for d in range(lower, n+1):
        slack = k*d-n
        if tight(full,d) if not slack else visit(full, d, slack):
            return d


solve = core.install(experiment)
if __name__ == '__main__':
    core.main()
