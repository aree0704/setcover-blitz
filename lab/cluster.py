"""Approximate future projection costs while deciding the static pivot order."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core
import plain

mode = int(os.getenv('CLUSTER', '2'))


def minimum(incident, sizes):
    if not all(incident):
        return -1
    n = len(incident)
    incident.sort(key=lambda js: (len(js), sum(map(sizes.__getitem__, js))))
    ranked = sorted(sizes, reverse=True)
    capacity = [0]
    for size in ranked:
        capacity.append(capacity[-1]+size)
        if capacity[-1] >= n:
            break
    lower = len(capacity)-1
    capacity.extend([n]*(n-lower))
    if mode:
        costs = sizes.copy()
        for start in range(0, n, abs(mode)):
            end = min(start+abs(mode), n)
            incident[start:] = sorted(incident[start:], key=lambda js: sum(map(costs.__getitem__, js)))
            for js in incident[start:end]:
                for j in js:
                    if mode > 0:
                        costs[j] -= 1
                    else:
                        costs[j] = 1
    incident.reverse()
    rows = [0]*len(sizes)
    for i, js in enumerate(incident):
        bit = 1 << i
        for j in js:
            rows[j] |= bit
    return plain.experiment(n, rows, incident, capacity, lower, ranked)


core.minimum = minimum
solve = core.solve
if __name__ == '__main__':
    core.main()
