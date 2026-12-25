"""Handle the zero-slack boundary with exact-cover bit masks or matching subsets."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core

mode = int(os.getenv('SLACK', '1'))


def experiment(n, rows, incident, capacity, lower, ranked):
    full = (1 << n)-1
    cache = [None]*(n+1)
    k = ranked[0]
    if mode and ranked[lower-1] == k:
        exact = [set() for i in range(n+1)]
        for row in rows:
            if row.bit_count()==k:
                exact[row.bit_length()].add(row)
    else:
        exact = None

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

    def tight(left, d):
        if d==1:
            return left in exact[left.bit_length()]
        for row in exact[left.bit_length()]:
            if row & left == row and tight(left ^ row, d-1):
                return True
        return False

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
            if exact and cap == k*d:
                for keep in options:
                    child = left & keep
                    size = child.bit_count()
                    if size < cap:
                        if not child or visit(child, d):
                            return True
                    elif size == cap and tight(child, d):
                        return True
            else:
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
