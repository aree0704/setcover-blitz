import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core


def experiment(n, rows, incident, capacity, lower, ranked):
    full = (1 << n)-1
    cache = [None]*(n+1)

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
        if visit(full, d):
            return d


solve = core.install(experiment)
if __name__ == '__main__':
    core.main()
