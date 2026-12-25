"""Break equal-size ties by the rarity of the other elements in a row."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core
import budget

mode = int(os.getenv('ORDER', '1'))


def minimum(incident, sizes):
    if not all(incident):
        return -1
    n = len(incident)
    ranked = sorted(sizes, reverse=True)
    capacity = [0]
    for size in ranked:
        capacity.append(capacity[-1]+size)
        if capacity[-1] >= n:
            break
    lower = len(capacity)-1
    capacity.extend([n]*(n-lower))
    if mode and ranked[0] == ranked[lower-1]:
        weights = [s*10000 for s in sizes]
        for js in incident:
            value = mode*len(js)
            for j in js:
                weights[j] += value
    else:
        weights = sizes
    incident.sort(key=lambda js: (len(js), sum(map(weights.__getitem__, js))), reverse=True)
    rows = [0]*len(sizes)
    for i, js in enumerate(incident):
        bit = 1 << i
        for j in js:
            rows[j] |= bit
    return budget.experiment(n, rows, incident, capacity, lower, ranked)


core.minimum = minimum
solve = core.solve
if __name__ == '__main__':
    core.main()
