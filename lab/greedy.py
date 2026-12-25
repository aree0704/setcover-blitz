"""Greedy from above, with pivot restriction and bounded exchanges."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core

mode = int(os.getenv('GREEDY', '3'))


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

    upper = n
    if mode:
        left = full
        picked = []
        while left:
            if mode in (1,3,5,7):
                best = 0
                for r in rows:
                    size = (r & left).bit_count()
                    if size > best:
                        winner, best = r, size
            else:
                p = left.bit_length()
                choices = cache[p] or build(p)
                winner = ((1 << p)-1) ^ min(choices, key=lambda a: (left & a).bit_count())
            left &= ~winner
            picked.append(winner)
        upper = len(picked)
        if mode >= 3 and upper > lower:
            tail = min(upper-1, (mode+1)//2)
            for i in range(upper-tail):
                rest = full
                for j, row in enumerate(picked[:-tail]):
                    if i != j:
                        rest &= ~row
                if not rest or visit(rest, tail):
                    upper -= 1
                    break
    for d in range(lower, upper):
        if visit(full, d):
            return d
    return upper


solve = core.install(experiment)
if __name__ == '__main__':
    core.main()
