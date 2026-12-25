"""Shared preparation for the experimental solvers. Run them from the repo root."""
import os


def solve(n, rows):
    incident = [[] for _ in range(n)]
    for j, row in enumerate(rows):
        while row:
            i = row.bit_length()-1
            incident[i].append(j)
            row ^= 1 << i
    return minimum(incident, list(map(int.bit_count, rows)))


def minimum(incident, sizes):
    if not all(incident):
        return -1
    n = len(incident)
    incident.sort(key=lambda js: (len(js), sum(map(sizes.__getitem__, js))), reverse=True)
    rows = [0]*len(sizes)
    for i, js in enumerate(incident):
        bit = 1 << i
        for j in js:
            rows[j] |= bit
    ranked = sorted(sizes, reverse=True)
    capacity = [0]
    for size in ranked:
        capacity.append(capacity[-1]+size)
        if capacity[-1] >= n:
            break
    lower = len(capacity)-1
    capacity.extend([n]*(n-lower))
    return experiment(n, rows, incident, capacity, lower, ranked)


def main():
    source = os.getenv('MAKEFUN_INPUT_DIR', '/input')
    dest = os.getenv('MAKEFUN_OUTPUT_DIR', '/output')
    name, = os.listdir(source)
    lines = iter(open(source+'/'+name, 'rb').read().splitlines())
    answers = []
    indexes = {str(i).encode(): i for i in range(40)}
    for _ in range(int(next(lines))):
        n, m = map(int, next(lines).split())
        incident = [[] for _ in range(n)]
        sizes = []
        for j in range(m):
            row = next(lines).split()[1:]
            sizes.append(len(row))
            for x in row:
                incident[indexes[x]].append(j)
        answers.append(str(minimum(incident, sizes)))
    with open(dest+'/'+name[:-3]+'.out', 'w') as f:
        f.write('\n'.join(answers)+'\n')


def install(search):
    global experiment
    experiment = search
    return solve
