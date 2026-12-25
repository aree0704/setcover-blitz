"""Bucket projected choices by required size. Combine with tight exact lookup."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core
import combo

mode = int(os.getenv('SUFFIX', '1'))


def experiment(n, rows, incident, capacity, lower, ranked):
    if lower == 1:
        return 1
    if mode and ranked[0] != ranked[lower-1]:
        return combo.experiment(n, rows, incident, capacity, lower, ranked)
    full = (1 << n)-1
    k = ranked[0]
    cache = [None]*(n+1)
    exact = [[] for i in range(n+1)]
    whole = set(rows)
    for x in rows:
        if x.bit_count() == k:
            exact[x.bit_length()].append(x)

    def build(p):
        prefix = (1 << p)-1
        options = []
        for row in sorted({rows[j] & prefix for j in incident[p-1]}, key=int.bit_count, reverse=True):
            for keep in options:
                if not row & keep:
                    break
            else:
                options.append(prefix ^ row)
        largest = p-options[0].bit_count()
        levels = [options]
        end = len(options)
        for need in range(1, largest+1):
            while p-options[end-1].bit_count() < need:
                end -= 1
            levels.append(options if end==len(options) else options[:end])
        levels.extend([()]*(p-largest))
        cache[p] = levels
        return levels

    def tight(left, d):
        if d == 1:
            return left in whole
        for x in exact[left.bit_length()]:
            if x & left == x and tight(left ^ x, d-1):
                return True
        return False

    def visit(left, d, count):
        p = left.bit_length()
        levels = cache[p] or build(p)
        d -= 1
        cap = capacity[d]
        need = count-cap
        options = levels[need] if need > 0 else levels[0]
        if mode == 0:
            if d == 0:
                for keep in options:
                    if not left & keep:
                        return True
            else:
                for keep in options:
                    child = left & keep
                    size = child.bit_count()
                    if size <= cap and (not child or visit(child, d, size)):
                        return True
            return False
        if d == 1:
            for keep in options:
                child = left & keep
                size = child.bit_count()
                if size < k:
                    if not child:
                        return True
                    q = child.bit_length()
                    for last in (cache[q] or build(q))[size]:
                        if not child & last:
                            return True
                elif size == k and child in whole:
                    return True
        else:
            for keep in options:
                child = left & keep
                size = child.bit_count()
                if size < cap:
                    if not child or visit(child, d, size):
                        return True
                elif size == cap and tight(child, d):
                    return True
        return False

    for d in range(lower, n+1):
        if visit(full, d, n):
            return d


solve = core.install(experiment)
if __name__ == '__main__':
    core.main()
